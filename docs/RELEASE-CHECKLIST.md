# Release Checklist

Use this checklist on a real desktop session. Headless CI can validate pipeline construction and bounded-memory behavior, but it cannot prove compositor permission UX or hardware audio routing.

## Desktop matrix

- Debian 12+ or Ubuntu 24.04+: X11 session.
- Debian 12+ or Ubuntu 24.04+: GNOME Wayland session.
- KDE Plasma Wayland with `xdg-desktop-portal-kde`.
- A two-display setup with the second display connected before launch.
- A second-display hot-plug and unplug while the app is idle.

## Capture matrix

- Primary display only.
- Second display only.
- All displays together.
- Confirm the exact monitor set in the Wayland portal dialog.
- Cancel the portal dialog and verify that no permission is remembered.
- Deny a requested audio source and verify the next attempt can retry.
- Stop normally and open the saved WebM.
- Close the app while recording and confirm the saved or recovered output.
- Fill or restrict the output folder enough to exercise the disk-space warning.

## Audio matrix

- Video only.
- Microphone only.
- PC audio only.
- Microphone and PC audio together.
- Select a non-default microphone and PC monitor source when `pactl` exposes them.
- Verify that the mixed track contains both sources without runaway memory growth.

## UI and accessibility

- Navigate Capture and Preferences with the keyboard only.
- Confirm visible focus at the minimum and default window sizes.
- Test long display and device names without clipping the primary action.
- Test system, light, and dark appearance modes.
- Test a high-DPI display and increased desktop text scaling.
- Enable reduced motion in the desktop accessibility settings and verify that state feedback remains clear.
- Confirm the recording indicator names the display scope and active audio sources.

## Artifact checks

```sh
./install.sh --check
python3 tools/check_desktop_runtime.py --strict
python3 tools/recording_smoke_test.py --scope primary --audio none --seconds 5
python3 tools/recording_smoke_test.py --scope secondary --audio microphone --seconds 5
python3 tools/recording_smoke_test.py --scope all --audio both --seconds 5
./packaging/build-deb.sh
dpkg-deb --info dist/linux-screen-recorder_0.1.0_all.deb
python3 tools/validate_recording.py "Videos/Screen Recordings/Screen Recording YYYY-MM-DD HH-MM-SS.webm"
```

Run the test suites before publishing:

```sh
PYTHONPATH=app python3 -m unittest discover -s tests -p 'test_*.py'
cmake -S . -B /tmp/screen-recorder-build -DCMAKE_BUILD_TYPE=Debug
cmake --build /tmp/screen-recorder-build --parallel 2
ctest --test-dir /tmp/screen-recorder-build --output-on-failure
```

For public releases, replace the maintainer contact in `packaging/debian/control`, publish a SHA-256 checksum for the `.deb`, and sign release artifacts through the chosen distribution channel.

For the follow-up Flatpak release, run `packaging/flatpak/build-flatpak.sh`, verify the same capture matrix on GNOME, KDE, and wlroots, then publish the bundle or submit the manifest to Flathub with a project-owned application ID.
