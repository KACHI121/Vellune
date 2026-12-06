from __future__ import annotations

import os
import shlex
import shutil
import subprocess
import time
import uuid
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Optional

try:
    import gi

    gi.require_version("Gio", "2.0")
    gi.require_version("GLib", "2.0")
    gi.require_version("Gst", "1.0")
    from gi.repository import Gio, GLib, Gst
except (ImportError, ValueError):
    Gio = None
    GLib = None
    Gst = None


class AudioMode(str, Enum):
    NONE = "none"
    MICROPHONE = "microphone"
    SYSTEM = "system"
    BOTH = "both"


class CaptureScope(str, Enum):
    PRIMARY = "primary"
    SECONDARY = "secondary"
    ALL = "all"


@dataclass(frozen=True)
class DisplayInfo:
    name: str
    x: int
    y: int
    width: int
    height: int
    primary: bool


@dataclass(frozen=True)
class AudioDevice:
    name: str
    description: str


@dataclass(frozen=True)
class AudioAvailability:
    microphone: bool
    system: bool
    detail: str
    microphone_devices: tuple[AudioDevice, ...] = ()
    system_devices: tuple[AudioDevice, ...] = ()


@dataclass(frozen=True)
class RecordingProfile:
    fps: int = 30
    max_width: int = 0
    max_height: int = 0
    bitrate: int = 4_000_000
    capture_cursor: bool = True
    microphone_device: str = "default"
    system_device: str = "@DEFAULT_MONITOR@"


@dataclass(frozen=True)
class PortalStream:
    node_id: int
    target_object: Optional[str]
    position: Optional[tuple[int, int]]
    size: Optional[tuple[int, int]]


@dataclass(frozen=True)
class RecordingResult:
    success: bool
    message: str
    output_path: Optional[Path] = None


MAX_VIDEO_QUEUE_BYTES = 32 * 1024 * 1024
MAX_VIDEO_QUEUE_BUFFERS = 4
MAX_AUDIO_QUEUE_BYTES = 1024 * 1024
MAX_AUDIO_QUEUE_BUFFERS = 8
MIN_FREE_SPACE_BYTES = 128 * 1024 * 1024
CRITICAL_FREE_SPACE_BYTES = 64 * 1024 * 1024

PORTAL_BUS_NAME = "org.freedesktop.portal.Desktop"
PORTAL_OBJECT_PATH = "/org/freedesktop/portal/desktop"
PORTAL_INTERFACE = "org.freedesktop.portal.ScreenCast"
PORTAL_REQUEST_INTERFACE = "org.freedesktop.portal.Request"
PORTAL_SESSION_INTERFACE = "org.freedesktop.portal.Session"


class PortalCaptureError(RuntimeError):
    pass


def validate_output_directory(directory: Path, minimum_free_bytes: int = MIN_FREE_SPACE_BYTES) -> tuple[bool, str]:
    try:
        directory.mkdir(parents=True, exist_ok=True)
    except OSError as error:
        return False, f"The recording folder cannot be created: {error}"
    if not directory.is_dir():
        return False, "The selected recording path is not a folder"
    if not os.access(directory, os.W_OK):
        return False, "The selected recording folder is not writable"
    try:
        free_bytes = shutil.disk_usage(directory).free
    except OSError as error:
        return False, f"Free disk space could not be checked: {error}"
    if free_bytes < minimum_free_bytes:
        return False, (
            f"Only {format_bytes(free_bytes)} is free in the recording folder. "
            f"At least {format_bytes(minimum_free_bytes)} is required."
        )
    return True, "Recording folder is ready"


def format_bytes(value: int) -> str:
    units = ("B", "KB", "MB", "GB", "TB")
    amount = float(max(0, value))
    for unit in units:
        if amount < 1024 or unit == units[-1]:
            if unit == "B":
                return f"{int(amount)} {unit}"
            return f"{amount:.1f} {unit}"
        amount /= 1024
    return "0 B"


def partial_recordings(directory: Path) -> tuple[Path, ...]:
    if not directory.exists() or not directory.is_dir():
        return ()
    return tuple(sorted(directory.glob(".*.webm.part")))


def recovered_recording_path(path: Path) -> Path:
    base_name = path.name
    if base_name.startswith("."):
        base_name = base_name[1:]
    if base_name.endswith(".part"):
        base_name = base_name[:-5]
    if base_name.endswith(".webm"):
        base_name = base_name[:-5]
    candidate = path.with_name(f"{base_name} (recovered).webm")
    suffix = 2
    while candidate.exists():
        candidate = path.with_name(f"{base_name} (recovered {suffix}).webm")
        suffix += 1
    return candidate


def recover_partial_recording(path: Path) -> Optional[Path]:
    if not path.exists() or path.stat().st_size == 0:
        return None
    recovered_path = recovered_recording_path(path)
    try:
        os.replace(path, recovered_path)
    except OSError:
        return None
    return recovered_path


class PortalCapture:
    def __init__(
        self,
        connection,
        session_handle: str,
        remote_fd: int,
        streams: tuple[PortalStream, ...],
    ) -> None:
        self.connection = connection
        self.session_handle = session_handle
        self.remote_fd = remote_fd
        self.streams = streams
        self._closed = False

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        try:
            if self.connection is not None and GLib is not None:
                self.connection.call_sync(
                    PORTAL_BUS_NAME,
                    self.session_handle,
                    PORTAL_SESSION_INTERFACE,
                    "Close",
                    GLib.Variant("()", ()),
                    None,
                    Gio.DBusCallFlags.NONE,
                    2000,
                    None,
                )
        except Exception:
            pass
        try:
            os.close(self.remote_fd)
        except OSError:
            pass


def _portal_variant_value(value):
    if GLib is not None and isinstance(value, GLib.Variant):
        return value.unpack()
    return value


def _portal_options(values: dict[str, tuple[str, object]]) -> dict[str, object]:
    if GLib is None:
        return {}
    return {key: GLib.Variant(signature, value) for key, (signature, value) in values.items()}


def _wait_for_portal_response(connection, request_path: str) -> dict[str, object]:
    if GLib is None or Gio is None:
        raise PortalCaptureError("GLib and GIO are required for Wayland screen sharing")

    result: dict[str, object] = {}
    loop = GLib.MainLoop()

    def handle_response(_connection, _sender, _object_path, _interface, _signal, parameters, _data):
        response_code, response_results = parameters.unpack()
        result["code"] = int(response_code)
        result["results"] = {
            key: _portal_variant_value(value) for key, value in response_results.items()
        }
        loop.quit()

    def handle_timeout():
        result["timed_out"] = True
        loop.quit()
        return False

    subscription_id = connection.signal_subscribe(
        PORTAL_BUS_NAME,
        PORTAL_REQUEST_INTERFACE,
        "Response",
        request_path,
        None,
        Gio.DBusSignalFlags.NONE,
        handle_response,
        None,
    )
    timeout_id = GLib.timeout_add(30000, handle_timeout)
    try:
        loop.run()
    finally:
        connection.signal_unsubscribe(subscription_id)
        if timeout_id and not result.get("timed_out"):
            try:
                GLib.source_remove(timeout_id)
            except Exception:
                pass

    if result.get("timed_out"):
        raise PortalCaptureError("The screen-sharing permission dialog timed out")
    response_code = int(result.get("code", 2))
    response_results = result.get("results", {})
    if response_code != 0:
        if response_code == 1:
            raise PortalCaptureError("Screen sharing was cancelled")
        reason = response_results.get("reason") if isinstance(response_results, dict) else None
        detail = str(reason) if reason else "The desktop portal rejected the screen-sharing request"
        raise PortalCaptureError(detail)
    return response_results if isinstance(response_results, dict) else {}


def _portal_streams(raw_streams) -> tuple[PortalStream, ...]:
    streams = []
    for raw_stream in raw_streams or ():
        if len(raw_stream) != 2:
            continue
        node_id, raw_properties = raw_stream
        properties = {
            key: _portal_variant_value(value) for key, value in (raw_properties or {}).items()
        }
        position = properties.get("position")
        size = properties.get("size")
        normalized_position = tuple(int(value) for value in position) if position else None
        normalized_size = tuple(int(value) for value in size) if size else None
        serial = properties.get("pipewire-serial")
        streams.append(
            PortalStream(
                node_id=int(node_id),
                target_object=str(serial) if serial is not None else None,
                position=normalized_position,
                size=normalized_size,
            )
        )
    return tuple(streams)


def portal_streams_match_displays(
    streams: tuple[PortalStream, ...],
    displays: tuple[DisplayInfo, ...],
) -> bool:
    if len(streams) != len(displays):
        return False
    if any(stream.position is None or stream.size is None for stream in streams):
        return True
    expected = {(display.x, display.y, display.width, display.height) for display in displays}
    actual = {
        (stream.position[0], stream.position[1], stream.size[0], stream.size[1])
        for stream in streams
        if stream.position is not None and stream.size is not None
    }
    return actual == expected


def describe_portal_streams(
    streams: tuple[PortalStream, ...],
    displays: tuple[DisplayInfo, ...],
) -> str:
    names = []
    for stream in streams:
        if stream.position is None or stream.size is None:
            continue
        match = next(
            (
                display.name
                for display in displays
                if (display.x, display.y, display.width, display.height)
                == (stream.position[0], stream.position[1], stream.size[0], stream.size[1])
            ),
            None,
        )
        if match is not None:
            names.append(match)
    if len(names) == len(streams):
        return ", ".join(names)
    return f"{len(streams)} monitor(s) selected by desktop portal"


class WaylandPortal:
    @classmethod
    def request_capture(
        cls,
        expected_displays: tuple[DisplayInfo, ...],
        multiple: bool,
        capture_cursor: bool = True,
    ) -> PortalCapture:
        if Gio is None or GLib is None:
            raise PortalCaptureError(
                "Wayland capture needs PyGObject, xdg-desktop-portal, and PipeWire"
            )

        try:
            connection = Gio.bus_get_sync(Gio.BusType.SESSION, None)
            proxy = Gio.DBusProxy.new_sync(
                connection,
                Gio.DBusProxyFlags.NONE,
                None,
                PORTAL_BUS_NAME,
                PORTAL_OBJECT_PATH,
                PORTAL_INTERFACE,
                None,
            )
        except Exception as error:
            raise PortalCaptureError(
                "The desktop portal is unavailable. Start the recorder from your graphical session."
            ) from error

        session_handle: Optional[str] = None
        remote_fd: Optional[int] = None
        try:
            token = uuid.uuid4().hex
            create_options = _portal_options(
                {
                    "handle_token": ("s", f"screen_recorder_{token}"),
                    "session_handle_token": ("s", f"session_{token}"),
                }
            )
            create_result = cls._call_request(
                connection,
                proxy,
                "CreateSession",
                GLib.Variant("(a{sv})", (create_options,)),
            )
            session_handle = str(create_result.get("session_handle", ""))
            if not session_handle:
                raise PortalCaptureError("The desktop portal did not create a capture session")

            select_options = _portal_options(
                {
                    "types": ("u", 1),
                    "multiple": ("b", multiple),
                    "cursor_mode": ("u", 2 if capture_cursor else 1),
                }
            )
            cls._call_request(
                connection,
                proxy,
                "SelectSources",
                GLib.Variant("(oa{sv})", (session_handle, select_options)),
            )
            start_options = _portal_options({})
            start_result = cls._call_request(
                connection,
                proxy,
                "Start",
                GLib.Variant("(osa{sv})", (session_handle, "", start_options)),
            )
            streams = _portal_streams(start_result.get("streams", ()))
            expected_count = max(1, len(expected_displays))
            if len(streams) != expected_count:
                raise PortalCaptureError(
                    f"Choose exactly {expected_count} monitor(s) in the screen-sharing dialog and try again"
                )
            if not portal_streams_match_displays(streams, expected_displays):
                raise PortalCaptureError(
                    "The portal selected a different monitor set than requested; choose the highlighted monitor(s) and try again"
                )

            remote_result, fd_list = connection.call_with_unix_fd_list_sync(
                PORTAL_BUS_NAME,
                PORTAL_OBJECT_PATH,
                PORTAL_INTERFACE,
                "OpenPipeWireRemote",
                GLib.Variant("(oa{sv})", (session_handle, {})),
                None,
                Gio.DBusCallFlags.NONE,
                5000,
                None,
                None,
            )
            fd_index = int(remote_result.unpack()[0])
            if fd_list is None:
                raise PortalCaptureError("The desktop portal did not return a PipeWire connection")
            remote_fd = fd_list.get(fd_index)
            return PortalCapture(connection, session_handle, remote_fd, streams)
        except PortalCaptureError:
            if remote_fd is not None:
                try:
                    os.close(remote_fd)
                except OSError:
                    pass
            if session_handle:
                cls._close_session(connection, session_handle)
            raise
        except Exception as error:
            if remote_fd is not None:
                try:
                    os.close(remote_fd)
                except OSError:
                    pass
            if session_handle:
                cls._close_session(connection, session_handle)
            raise PortalCaptureError(f"The desktop portal could not start capture: {error}") from error

    @staticmethod
    def _call_request(connection, proxy, method: str, parameters) -> dict[str, object]:
        request_path = str(
            proxy.call_sync(
                method,
                parameters,
                Gio.DBusCallFlags.NONE,
                5000,
                None,
            ).unpack()[0]
        )
        return _wait_for_portal_response(connection, request_path)

    @staticmethod
    def _close_session(connection, session_handle: str) -> None:
        try:
            connection.call_sync(
                PORTAL_BUS_NAME,
                session_handle,
                PORTAL_SESSION_INTERFACE,
                "Close",
                GLib.Variant("()", ()),
                None,
                Gio.DBusCallFlags.NONE,
                2000,
                None,
            )
        except Exception:
            pass


def select_displays(displays: tuple[DisplayInfo, ...], scope: CaptureScope) -> tuple[DisplayInfo, ...]:
    if not displays:
        return ()

    if scope is CaptureScope.ALL:
        return displays

    if scope is CaptureScope.SECONDARY:
        secondary = tuple(display for display in displays if not display.primary)
        return secondary[:1]

    primary = next((display for display in displays if display.primary), displays[0])
    return (primary,)


def combined_bounds(displays: tuple[DisplayInfo, ...]) -> DisplayInfo:
    if not displays:
        raise ValueError("at least one display is required")

    min_x = min(display.x for display in displays)
    min_y = min(display.y for display in displays)
    max_x = max(display.x + display.width for display in displays)
    max_y = max(display.y + display.height for display in displays)
    return DisplayInfo(
        name="Combined desktop",
        x=min_x,
        y=min_y,
        width=max_x - min_x,
        height=max_y - min_y,
        primary=True,
    )


def _video_queue(name: str = "video_queue") -> str:
    return (
        f"queue name={name} max-size-buffers={MAX_VIDEO_QUEUE_BUFFERS} "
        f"max-size-bytes={MAX_VIDEO_QUEUE_BYTES} max-size-time=0 leaky=downstream"
    )


def _audio_queue() -> str:
    return (
        f"queue max-size-buffers={MAX_AUDIO_QUEUE_BUFFERS} "
        f"max-size-bytes={MAX_AUDIO_QUEUE_BYTES} max-size-time=1000000000 leaky=downstream"
    )


def _audio_branches(audio_mode: AudioMode, profile: RecordingProfile) -> str:
    audio_queue = _audio_queue()
    microphone_device = shlex.quote(profile.microphone_device)
    system_device = shlex.quote(profile.system_device)
    microphone_branch = (
        f"pulsesrc name=microphone device={microphone_device} ! audioconvert ! audioresample ! "
        f"{audio_queue} ! vorbisenc quality=0.4 ! {audio_queue} ! mux."
    )
    system_branch = (
        f"pulsesrc name=system_audio device={system_device} ! audioconvert ! "
        f"audioresample ! {audio_queue} ! vorbisenc quality=0.4 ! {audio_queue} ! mux."
    )

    if audio_mode is AudioMode.NONE:
        return ""
    if audio_mode is AudioMode.MICROPHONE:
        return microphone_branch
    if audio_mode is AudioMode.SYSTEM:
        return system_branch
    return (
        f"pulsesrc name=microphone device={microphone_device} ! audioconvert ! audioresample ! {audio_queue} ! mixer. "
        f"pulsesrc name=system_audio device={system_device} ! audioconvert ! audioresample ! "
        f"{audio_queue} ! mixer. audiomixer name=mixer ! audioconvert ! audioresample ! "
        f"vorbisenc quality=0.4 ! {audio_queue} ! mux."
    )


def _scaled_video_size(display: DisplayInfo, profile: RecordingProfile) -> tuple[int, int]:
    if profile.max_width <= 0 or profile.max_height <= 0:
        return display.width, display.height
    scale = min(1.0, profile.max_width / display.width, profile.max_height / display.height)
    width = max(2, int(display.width * scale) // 2 * 2)
    height = max(2, int(display.height * scale) // 2 * 2)
    return width, height


def _video_scale(display: DisplayInfo, profile: RecordingProfile) -> str:
    width, height = _scaled_video_size(display, profile)
    if width == display.width and height == display.height:
        return "identity"
    return f"videoscale ! video/x-raw,width={width},height={height}"


def _video_encoder(profile: RecordingProfile) -> str:
    return f"vp8enc deadline=1 cpu-used=4 target-bitrate={profile.bitrate}"


def build_gstreamer_pipeline(
    display: DisplayInfo,
    audio_mode: AudioMode,
    output_path: Path,
    profile: RecordingProfile | None = None,
) -> str:
    profile = profile or RecordingProfile()
    if display.width <= 0 or display.height <= 0:
        raise ValueError("display dimensions must be greater than zero")
    if profile.fps <= 0:
        raise ValueError("fps must be greater than zero")

    display_name = shlex.quote(os.environ.get("DISPLAY", ":0"))
    output_location = shlex.quote(str(output_path))
    video_queue = _video_queue()
    video_branch = (
        f"ximagesrc display-name={display_name} use-damage=false "
        f"startx={display.x} starty={display.y} "
        f"endx={display.x + display.width - 1} endy={display.y + display.height - 1} "
        f"show-pointer={'true' if profile.capture_cursor else 'false'} ! video/x-raw,framerate={profile.fps}/1 ! videoconvert ! "
        f"{_video_scale(display, profile)} ! {video_queue} ! {_video_encoder(profile)} ! "
        f"{_video_queue('video_queue_encoder')} ! mux."
    )

    audio_branch = _audio_branches(audio_mode, profile)
    return f"{video_branch} {audio_branch} webmmux name=mux ! filesink location={output_location}"


def _portal_layout_positions(
    display: DisplayInfo,
    streams: tuple[PortalStream, ...],
) -> tuple[tuple[int, int], ...]:
    positions = [stream.position for stream in streams]
    if all(position is not None for position in positions):
        min_x = min(position[0] for position in positions if position is not None)
        min_y = min(position[1] for position in positions if position is not None)
        return tuple(
            (position[0] - min_x, position[1] - min_y)
            for position in positions
            if position is not None
        )

    fallback_positions = []
    cursor_x = 0
    for stream in streams:
        fallback_positions.append((cursor_x, 0))
        cursor_x += stream.size[0] if stream.size else max(1, display.width // len(streams))
    return tuple(fallback_positions)


def build_wayland_gstreamer_pipeline(
    display: DisplayInfo,
    audio_mode: AudioMode,
    output_path: Path,
    streams: tuple[PortalStream, ...],
    pipewire_fds: tuple[int, ...],
    profile: RecordingProfile | None = None,
) -> str:
    profile = profile or RecordingProfile()
    if display.width <= 0 or display.height <= 0:
        raise ValueError("display dimensions must be greater than zero")
    if profile.fps <= 0:
        raise ValueError("fps must be greater than zero")
    if not streams:
        raise ValueError("at least one PipeWire stream is required")
    if len(streams) != len(pipewire_fds):
        raise ValueError("each PipeWire stream requires one file descriptor")

    output_location = shlex.quote(str(output_path))
    video_queue = _video_queue()
    source_branches = []
    for index, (stream, pipewire_fd) in enumerate(zip(streams, pipewire_fds)):
        target = (
            f"target-object={shlex.quote(stream.target_object)}"
            if stream.target_object is not None
            else f"path={stream.node_id}"
        )
        source = (
            f"pipewiresrc fd={pipewire_fd} {target} do-timestamp=true ! "
            f"videoconvert ! videorate ! video/x-raw,framerate={profile.fps}/1"
        )
        if len(streams) == 1:
            source_branches.append(
                f"{source} ! {video_queue} ! {_video_scale(display, profile)} ! {_video_encoder(profile)} ! "
                f"{_video_queue('video_queue_encoder')} ! mux."
            )
        else:
            source_branches.append(
                f"{source} ! {_video_queue(f'video_queue_source_{index}')} ! video_compositor.sink_{index}"
            )

    if len(streams) == 1:
        video_branch = source_branches[0]
    else:
        positions = _portal_layout_positions(display, streams)
        compositor_properties = " ".join(
            f"sink_{index}::xpos={position[0]} sink_{index}::ypos={position[1]}"
            for index, position in enumerate(positions)
        )
        video_branch = (
            f"compositor name=video_compositor background=black {compositor_properties} ! "
            f"video/x-raw,width={display.width},height={display.height},framerate={profile.fps}/1 ! "
            f"videoconvert ! {_video_scale(display, profile)} ! {video_queue} ! {_video_encoder(profile)} ! "
            f"{_video_queue('video_queue_encoder')} ! mux. {' '.join(source_branches)}"
        )

    audio_branch = _audio_branches(audio_mode, profile)
    return f"{video_branch} {audio_branch} webmmux name=mux ! filesink location={output_location}"


def detect_audio_availability() -> AudioAvailability:
    if shutil.which("wpctl") is None:
        return AudioAvailability(False, False, "PipeWire control is not available")

    try:
        result = subprocess.run(
            ["wpctl", "status"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
            timeout=2,
        )
    except (OSError, subprocess.TimeoutExpired):
        return AudioAvailability(False, False, "The audio session is not reachable")

    if result.returncode != 0:
        return AudioAvailability(False, False, "The audio session is not reachable")

    microphone_devices: list[AudioDevice] = []
    system_devices: list[AudioDevice] = []
    pactl = shutil.which("pactl")
    if pactl is not None:
        try:
            sources = subprocess.run(
                [pactl, "list", "short", "sources"],
                capture_output=True,
                text=True,
                check=False,
                timeout=2,
            )
        except (OSError, subprocess.TimeoutExpired):
            sources = None
        if sources is not None and sources.returncode == 0:
            for line in sources.stdout.splitlines():
                fields = line.split()
                if len(fields) < 2:
                    continue
                name = fields[1]
                device = AudioDevice(name, name)
                if name.endswith(".monitor"):
                    system_devices.append(device)
                else:
                    microphone_devices.append(device)

    return AudioAvailability(
        True,
        True,
        "PipeWire audio sources available",
        tuple(microphone_devices),
        tuple(system_devices),
    )


def audio_mode_available(mode: AudioMode, availability: AudioAvailability) -> bool:
    if mode is AudioMode.NONE:
        return True
    if mode is AudioMode.MICROPHONE:
        return availability.microphone
    if mode is AudioMode.SYSTEM:
        return availability.system
    return availability.microphone and availability.system


def validate_recording_file(path: Path, timeout_seconds: int = 10) -> tuple[bool, str]:
    if not path.exists():
        return False, "The recording file does not exist"
    if path.stat().st_size == 0:
        return False, "The recording file is empty"
    if Gst is None:
        return False, "GStreamer is not available for playback validation"
    try:
        Gst.init(None)
        pipeline = Gst.parse_launch(
            f"playbin uri={shlex.quote(path.resolve().as_uri())} "
            "video-sink=fakesink audio-sink=fakesink"
        )
        bus = pipeline.get_bus()
        pipeline.set_state(Gst.State.PAUSED)
        message = bus.timed_pop_filtered(
            timeout_seconds * Gst.SECOND,
            Gst.MessageType.ASYNC_DONE | Gst.MessageType.ERROR | Gst.MessageType.EOS,
        )
        pipeline.set_state(Gst.State.NULL)
    except Exception as error:
        return False, f"Playback validation could not start: {error}"
    if message is None:
        return False, "Playback validation timed out"
    if message.type == Gst.MessageType.ERROR:
        error, debug = message.parse_error()
        return False, debug or str(error)
    return True, "GStreamer opened the recording successfully"


def is_wayland_session(session_type: str, wayland_display: str) -> bool:
    return session_type.lower() == "wayland" or (not session_type and bool(wayland_display))


class Recorder:
    def __init__(self) -> None:
        self._pipeline = None
        self._started_at = 0.0
        self._output_path: Optional[Path] = None
        self._temporary_output_path: Optional[Path] = None
        self._portal_capture: Optional[PortalCapture] = None
        self._pipewire_fds: list[int] = []
        self._dropped_frames = 0
        self._capture_summary = ""

    @property
    def is_recording(self) -> bool:
        return self._pipeline is not None

    @property
    def elapsed_seconds(self) -> int:
        if not self.is_recording:
            return 0
        return max(0, int(time.monotonic() - self._started_at))

    @property
    def output_path(self) -> Optional[Path]:
        return self._output_path

    @property
    def temporary_output_path(self) -> Optional[Path]:
        return self._temporary_output_path

    @property
    def file_size(self) -> int:
        path = self._temporary_output_path or self._output_path
        if path is None:
            return 0
        try:
            return path.stat().st_size
        except OSError:
            return 0

    @property
    def dropped_frames(self) -> int:
        return self._dropped_frames

    @property
    def capture_summary(self) -> str:
        return self._capture_summary

    def _handle_queue_overrun(self, *_args) -> None:
        self._dropped_frames += 1

    def start(
        self,
        display: DisplayInfo,
        audio_mode: AudioMode,
        output_path: Path,
        selected_displays: tuple[DisplayInfo, ...] = (),
        profile: RecordingProfile | None = None,
    ) -> RecordingResult:
        profile = profile or RecordingProfile()
        if self.is_recording:
            return RecordingResult(False, "A recording is already in progress")
        if Gst is None:
            return RecordingResult(False, "GStreamer is not available on this system")
        wayland = is_wayland_session(
            os.environ.get("XDG_SESSION_TYPE", ""),
            os.environ.get("WAYLAND_DISPLAY", ""),
        )
        if not wayland and not os.environ.get("DISPLAY"):
            return RecordingResult(False, "No X11 display is available for capture")

        directory_ready, directory_detail = validate_output_directory(output_path.parent)
        if not directory_ready:
            return RecordingResult(False, directory_detail)
        temporary_output_path = output_path.with_name(f".{output_path.name}.part")
        if temporary_output_path.exists():
            return RecordingResult(
                False,
                f"A partial recording already exists at {temporary_output_path}. Recover or remove it before recording.",
            )
        portal_capture: Optional[PortalCapture] = None
        pipewire_fds: tuple[int, ...] = ()

        try:
            Gst.init(None)
            if wayland:
                if Gst.ElementFactory.find("pipewiresrc") is None:
                    return RecordingResult(False, "GStreamer PipeWire support is not installed")
                expected_displays = selected_displays or (display,)
                portal_capture = WaylandPortal.request_capture(
                    expected_displays,
                    multiple=len(expected_displays) > 1,
                    capture_cursor=profile.capture_cursor,
                )
                duplicated_fds = []
                try:
                    for _stream in portal_capture.streams:
                        duplicated_fds.append(os.dup(portal_capture.remote_fd))
                except OSError:
                    for duplicated_fd in duplicated_fds:
                        os.close(duplicated_fd)
                    raise
                pipewire_fds = tuple(duplicated_fds)
                pipeline_description = build_wayland_gstreamer_pipeline(
                    display,
                    audio_mode,
                    temporary_output_path,
                    portal_capture.streams,
                    pipewire_fds,
                    profile,
                )
            else:
                pipeline_description = build_gstreamer_pipeline(
                    display,
                    audio_mode,
                    temporary_output_path,
                    profile,
                )

            pipeline = Gst.parse_launch(pipeline_description)
            for element_name in ("video_queue", "video_queue_encoder"):
                queue = pipeline.get_by_name(element_name)
                if queue is not None:
                    queue.connect("overrun", self._handle_queue_overrun)
            for index in range(len(portal_capture.streams) if portal_capture is not None else 0):
                queue = pipeline.get_by_name(f"video_queue_source_{index}")
                if queue is not None:
                    queue.connect("overrun", self._handle_queue_overrun)
            result = pipeline.set_state(Gst.State.PLAYING)
            if result == Gst.StateChangeReturn.FAILURE:
                pipeline.set_state(Gst.State.NULL)
                for pipewire_fd in pipewire_fds:
                    os.close(pipewire_fd)
                if portal_capture is not None:
                    portal_capture.close()
                return RecordingResult(False, "The capture pipeline could not start")
        except PortalCaptureError as error:
            for pipewire_fd in pipewire_fds:
                try:
                    os.close(pipewire_fd)
                except OSError:
                    pass
            if portal_capture is not None:
                portal_capture.close()
            return RecordingResult(False, str(error))
        except Exception as error:
            for pipewire_fd in pipewire_fds:
                try:
                    os.close(pipewire_fd)
                except OSError:
                    pass
            if portal_capture is not None:
                portal_capture.close()
            return RecordingResult(False, f"The capture pipeline could not start: {error}")

        self._pipeline = pipeline
        self._started_at = time.monotonic()
        self._output_path = output_path
        self._temporary_output_path = temporary_output_path
        self._portal_capture = portal_capture
        self._pipewire_fds = list(pipewire_fds)
        self._dropped_frames = 0
        if wayland and portal_capture is not None:
            self._capture_summary = describe_portal_streams(
                portal_capture.streams,
                selected_displays or (display,),
            )
        elif selected_displays:
            self._capture_summary = ", ".join(display_info.name for display_info in selected_displays)
        else:
            self._capture_summary = display.name
        return RecordingResult(True, "Recording started", output_path)

    def _release_capture_resources(self) -> None:
        for pipewire_fd in self._pipewire_fds:
            try:
                os.close(pipewire_fd)
            except OSError:
                pass
        self._pipewire_fds = []
        if self._portal_capture is not None:
            self._portal_capture.close()
            self._portal_capture = None

    def stop(self) -> RecordingResult:
        if self._pipeline is None or self._output_path is None or self._temporary_output_path is None:
            return RecordingResult(False, "No recording is in progress")

        pipeline = self._pipeline
        output_path = self._output_path
        temporary_output_path = self._temporary_output_path
        bus = pipeline.get_bus()
        pipeline.send_event(Gst.Event.new_eos())
        message = bus.timed_pop_filtered(
            10 * Gst.SECOND,
            Gst.MessageType.EOS | Gst.MessageType.ERROR,
        )
        pipeline.set_state(Gst.State.NULL)
        self._release_capture_resources()
        self._pipeline = None
        self._output_path = None
        self._temporary_output_path = None

        if message is not None and message.type == Gst.MessageType.ERROR:
            error, debug = message.parse_error()
            detail = debug or str(error)
            return self._recover_partial(
                temporary_output_path,
                f"Recording could not be finalized: {detail}",
            )
        if message is None:
            return self._recover_partial(
                temporary_output_path,
                "Recording finalization timed out; a partial recording was preserved.",
            )
        if not temporary_output_path.exists() or temporary_output_path.stat().st_size == 0:
            return RecordingResult(False, "The recording file was not created", temporary_output_path)
        try:
            os.replace(temporary_output_path, output_path)
        except OSError as error:
            return self._recover_partial(
                temporary_output_path,
                f"The recording could not be moved into place: {error}",
            )
        if not output_path.exists() or output_path.stat().st_size == 0:
            return RecordingResult(False, "The recording file was not created", output_path)
        return RecordingResult(True, "Recording saved", output_path)

    def _recover_partial(self, temporary_output_path: Path, message: str) -> RecordingResult:
        if not temporary_output_path.exists() or temporary_output_path.stat().st_size == 0:
            return RecordingResult(False, message, temporary_output_path)
        recovered_path = recovered_recording_path(temporary_output_path)
        try:
            os.replace(temporary_output_path, recovered_path)
        except OSError:
            recovered_path = temporary_output_path
        return RecordingResult(False, f"{message} Partial output was preserved.", recovered_path)
