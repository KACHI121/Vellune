#!/usr/bin/env python3

from __future__ import annotations

import argparse
import os
import sys
import time
from datetime import datetime
from pathlib import Path

from PyQt6.QtWidgets import QApplication

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from screen_recorder.backend import (
    AudioMode,
    CaptureScope,
    DisplayInfo,
    Recorder,
    audio_mode_available,
    combined_bounds,
    detect_audio_availability,
    select_displays,
    validate_recording_file,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Record a short bounded smoke-test clip")
    parser.add_argument("--scope", choices=[scope.value for scope in CaptureScope], default=CaptureScope.PRIMARY.value)
    parser.add_argument("--audio", choices=[mode.value for mode in AudioMode], default=AudioMode.NONE.value)
    parser.add_argument("--seconds", type=int, default=5)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    duration = max(1, min(args.seconds, 30))
    scope = CaptureScope(args.scope)
    audio_mode = AudioMode(args.audio)

    application = QApplication(sys.argv)
    displays = tuple(
        DisplayInfo(
            screen.name() or f"Display {index + 1}",
            screen.geometry().x(),
            screen.geometry().y(),
            screen.geometry().width(),
            screen.geometry().height(),
            screen == application.primaryScreen(),
        )
        for index, screen in enumerate(application.screens())
    )
    selected = select_displays(displays, scope)
    if not selected:
        print("Requested display scope is unavailable", file=sys.stderr)
        return 1

    availability = detect_audio_availability()
    if not audio_mode_available(audio_mode, availability):
        print(availability.detail, file=sys.stderr)
        return 1

    output = args.output or Path("/tmp") / f"linux-screen-recorder-smoke-{datetime.now().strftime('%Y%m%d-%H%M%S')}.webm"
    display = combined_bounds(selected) if scope is CaptureScope.ALL else selected[0]
    recorder = Recorder()
    if os.environ.get("XDG_SESSION_TYPE", "").lower() == "wayland":
        print("If the desktop screen-sharing dialog appears, select the requested monitor(s) and confirm sharing.", flush=True)
    result = recorder.start(display, audio_mode, output, selected_displays=selected)
    if not result.success:
        print(result.message, file=sys.stderr)
        return 1
    print(f"recording {recorder.capture_summary} for {duration}s")
    time.sleep(duration)
    result = recorder.stop()
    if not result.success:
        print(result.message, file=sys.stderr)
        if result.output_path is not None:
            print(f"partial output: {result.output_path}", file=sys.stderr)
        return 1
    valid, detail = validate_recording_file(result.output_path)
    print(f"saved: {result.output_path}")
    print(f"playback validation: {detail}")
    return 0 if valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
