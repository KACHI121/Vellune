# Vellune

Native Linux screen recorder foundation described in [`docs/PRD.md`](docs/PRD.md).

Vellune is local-first and privacy-oriented: recordings stay on the device,
screen/audio access is explicit, and the current application has no account,
upload, or telemetry requirement.

## Documentation

- [`CONTRIBUTING.md`](CONTRIBUTING.md) — development setup and pull requests.
- [`SUPPORT.md`](SUPPORT.md) — troubleshooting and issue reports.
- [`SECURITY.md`](SECURITY.md) — private vulnerability reporting and security expectations.
- [`PRIVACY.md`](PRIVACY.md) — local data and permission behavior.
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — capture, audio, and memory boundaries.
- [`docs/PLATFORM-SUPPORT.md`](docs/PLATFORM-SUPPORT.md) — supported sessions and limitations.
- [`docs/RELEASE-PROCESS.md`](docs/RELEASE-PROCESS.md) — artifact and release procedure.
- [`docs/LICENSING.md`](docs/LICENSING.md) — source, runtime, and branding licensing.

The repository contains a bounded-memory recording core and an installable PyQt6/GStreamer desktop app. The desktop app supports X11 capture through `ximagesrc` and Wayland capture through the XDG desktop portal and PipeWire.

## Current scope

- Thread-safe bounded frame queue.
- Byte and frame admission limits.
- Explicit recording lifecycle controller.
- CMake and CTest build.
- No Qt, PipeWire, FFmpeg, or GStreamer dependency is required for the C++ core tests.

The queue rejects frames that exceed its byte budget and rejects new frames when either the byte or frame limit is full. It never stores the complete recording in memory. Capture backends should pass ownership of one frame at a time and treat a rejected frame as a dropped frame rather than retrying indefinitely.

## Build and test

Use a temporary build directory and a small build parallelism value while developing:

```sh
cmake -S . -B /tmp/screen-recorder-build -DCMAKE_BUILD_TYPE=Debug
cmake --build /tmp/screen-recorder-build --parallel 2
ctest --test-dir /tmp/screen-recorder-build --output-on-failure
```

The C++ development headers for Qt, PipeWire, FFmpeg, and GStreamer are not available in the current environment, so the native C++ target remains the dependency-free core. The installable desktop prototype uses the already available PyQt6 and GStreamer runtime bindings.

## Install the desktop prototype

The repository also includes a PyQt6/GStreamer desktop application. It installs to the current user without root access:

```sh
./install.sh
```

It creates a desktop entry under the user data directory and a `linux-screen-recorder` launcher under `~/.local/bin` unless `XDG_BIN_HOME` is set. The app detects displays through Qt and supports primary, second, and combined display scope selection. Its X11 backend records WebM through GStreamer with bounded video and audio queues. On Wayland it asks the desktop portal for monitor permission, receives PipeWire streams, and composites selected displays into one recording.

The audio dialog exposes microphone, PC audio, both, and video-only modes. PC audio and combined capture depend on a reachable PipeWire/Pulse-compatible audio session.

Preferences include frame rate, maximum resolution, video bitrate, pointer capture, audio-device selection, appearance, and an app-focused recording shortcut. The app writes to a bounded hidden partial file while recording, atomically moves a completed WebM into place, and offers recovery for unfinished files after an interrupted session. The footer reports written bytes, free disk space, and queue overruns while recording.

Before the first recording that uses a feature, the app shows a local consent dialog for screen capture, microphone input, and/or PC audio. Approved choices are stored per Linux user so the app does not repeatedly interrupt normal recording. On Wayland, the local consent dialog is followed by the desktop's system screen-sharing dialog, which remains the authoritative OS permission.

### Wayland runtime dependencies

On Debian, Ubuntu, or Kali with GNOME, install the runtime services before launching:

```sh
sudo apt update
sudo apt install \
  python3-pyqt6 \
  python3-gi \
  gir1.2-gst-plugins-base-1.0 \
  gstreamer1.0-plugins-base \
  gstreamer1.0-plugins-good \
  gstreamer1.0-x \
  gstreamer1.0-pulseaudio \
  gstreamer1.0-pipewire \
  pulseaudio-utils \
  xdg-desktop-portal \
  xdg-desktop-portal-gnome \
  pipewire \
  pipewire-pulse \
  wireplumber
systemctl --user --now enable pipewire pipewire-pulse wireplumber
systemctl --user restart xdg-desktop-portal
```

KDE users should install `xdg-desktop-portal-kde` instead of `xdg-desktop-portal-gnome`. Log out and back in after installing desktop services. Do not launch the recorder with `sudo`, because the portal and PipeWire session belong to the logged-in desktop user.

Check the runtime before installing:

```sh
./install.sh --check
python3 tools/check_desktop_runtime.py --strict
```

From the repository checkout, a short real capture can exercise the portal, encoder, and playback validator without retaining unbounded frames:

```sh
python3 tools/recording_smoke_test.py --scope primary --audio none --seconds 5
python3 tools/recording_smoke_test.py --scope secondary --audio microphone --seconds 5
python3 tools/recording_smoke_test.py --scope all --audio both --seconds 5
```

### Build a Debian package

For open-source distribution on Debian-family systems with Python 3.11 or newer, build the package and let `apt` resolve its declared dependencies. The tested baseline is Debian 12+ or Ubuntu 24.04+; older releases may need a separately supported package build:

```sh
./packaging/build-deb.sh
sudo apt install ./dist/linux-screen-recorder_0.1.0_all.deb
```

The package declares Python, PyQt6, GStreamer, PipeWire, WirePlumber, and the desktop portal runtime. GNOME, KDE, and wlroots users can use the matching portal backend through the package's recommended dependencies.

The current release artifact targets Debian-family systems. A Flatpak manifest and bounded build wrapper are available under [`packaging/flatpak`](packaging/flatpak); publish it only after the PyQt6/GStreamer runtime and portal permissions are verified on GNOME, KDE, and wlroots desktops.

The repository is currently an early public baseline. Review
[`docs/PLATFORM-SUPPORT.md`](docs/PLATFORM-SUPPORT.md) before treating a
distribution or compositor as supported.

Create release verification artifacts after building:

```sh
./packaging/create-release-artifacts.sh
GPG_KEY=<key-id> ./packaging/create-release-artifacts.sh
```

The first command creates a SHA-256 checksum. The second also creates an ASCII-armored detached signature; signing is intentionally opt-in so the maintainer's private key never belongs in the repository.

On Wayland, the portal dialog is the authority for monitor permission. For a single-display recording, choose the requested monitor in that dialog; for combined recording, choose all requested monitors. This is required by the desktop security model and cannot be bypassed safely by the application.

### Validate a recording

The application performs a lightweight GStreamer playback check after saving. A recording can also be validated without opening the UI:

```sh
python3 tools/validate_recording.py "/path/to/recording.webm"
```

For the full real-desktop test matrix, see [`docs/RELEASE-CHECKLIST.md`](docs/RELEASE-CHECKLIST.md).

## Memory-safety rules for future work

1. Every producer-to-consumer queue must have both a byte limit and an item limit.
2. Do not retain raw frames after they are handed to the encoder or dropped.
3. Never load a complete recording into memory for finalization, validation, or preview.
4. Prefer PipeWire buffer ownership or bounded buffer pools over copying full frames.
5. Add a stress test before increasing a queue limit or introducing a new media buffer.
6. Keep development builds in `/tmp` or another explicitly bounded location instead of repeatedly writing large artifacts into the repository.
