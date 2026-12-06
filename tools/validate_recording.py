#!/usr/bin/env python3

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from screen_recorder.backend import validate_recording_file


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a screen recording with GStreamer")
    parser.add_argument("recording", type=Path)
    parser.add_argument("--timeout", type=int, default=10)
    args = parser.parse_args()
    valid, detail = validate_recording_file(args.recording, max(1, args.timeout))
    print(detail)
    return 0 if valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
