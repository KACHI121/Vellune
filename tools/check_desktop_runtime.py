#!/usr/bin/env python3

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys

from PyQt6.QtWidgets import QApplication

try:
    import gi

    gi.require_version("Gio", "2.0")
    gi.require_version("Gst", "1.0")
    from gi.repository import Gio, Gst
except (ImportError, ValueError):
    Gio = None
    Gst = None


def command_ok(command: list[str]) -> tuple[bool, str]:
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=3, check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        return False, str(error)
    detail = (result.stdout or result.stderr).strip().splitlines()
    return result.returncode == 0, detail[0] if detail else "no output"


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect the Vellune desktop runtime")
    parser.add_argument("--strict", action="store_true", help="return failure when required runtime checks fail")
    args = parser.parse_args()

    session = os.environ.get("XDG_SESSION_TYPE", "unknown").lower()
    print(f"session: {session}")
    print(f"desktop: {os.environ.get('XDG_CURRENT_DESKTOP', 'unknown')}")
    print(f"display: {os.environ.get('DISPLAY', 'unset')}")
    print(f"wayland: {os.environ.get('WAYLAND_DISPLAY', 'unset')}")

    application = QApplication.instance() or QApplication(sys.argv)
    screens = application.screens()
    print(f"displays: {len(screens)}")
    for index, screen in enumerate(screens, start=1):
        geometry = screen.geometry()
        marker = " primary" if screen == application.primaryScreen() else ""
        print(f"  display {index}: {screen.name() or 'unnamed'} {geometry.width()}x{geometry.height()}{marker}")

    failures = []
    if session == "wayland":
        portal_paths = (shutil.which("xdg-desktop-portal"), "/usr/libexec/xdg-desktop-portal", "/usr/lib/xdg-desktop-portal")
        portal_available = any(path and os.path.exists(path) for path in portal_paths)
        print(f"portal executable: {'ok' if portal_available else 'missing'}")
        if not portal_available:
            failures.append("xdg-desktop-portal")
        if Gio is None:
            print("session bus: unavailable (PyGObject missing)")
            failures.append("PyGObject")
        else:
            try:
                connection = Gio.bus_get_sync(Gio.BusType.SESSION, None)
                Gio.DBusProxy.new_sync(
                    connection,
                    Gio.DBusProxyFlags.NONE,
                    None,
                    "org.freedesktop.portal.Desktop",
                    "/org/freedesktop/portal/desktop",
                    "org.freedesktop.portal.ScreenCast",
                    None,
                )
                print("session bus: screen-cast portal reachable")
            except Exception as error:
                print(f"session bus: unavailable ({error})")
                failures.append("screen-cast portal session")

    audio_ok, audio_detail = command_ok(["wpctl", "status"])
    print(f"PipeWire audio: {'ok' if audio_ok else 'unavailable'} ({audio_detail})")
    if not audio_ok:
        failures.append("PipeWire audio")

    if Gst is None:
        print("GStreamer: unavailable")
        failures.append("GStreamer")
    else:
        Gst.init(None)
        required_plugins = ("ximagesrc", "pipewiresrc", "pulsesrc", "vp8enc", "vorbisenc", "webmmux", "compositor")
        missing_plugins = [name for name in required_plugins if Gst.ElementFactory.find(name) is None]
        print(f"GStreamer plugins: {'ok' if not missing_plugins else 'missing ' + ', '.join(missing_plugins)}")
        failures.extend(missing_plugins)

    if args.strict and failures:
        print("failed checks: " + ", ".join(failures))
        return 1
    if failures:
        print("runtime warnings: " + ", ".join(failures))
    else:
        print("runtime checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
