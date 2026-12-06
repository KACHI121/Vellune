# Platform Support

## Current target

Vellune targets desktop Linux distributions with Python 3.11 or newer, Qt 6,
GStreamer, PyGObject, PipeWire/PulseAudio-compatible audio, and the relevant
desktop portal components.

## Session support

| Session | Capture path | Status |
|---|---|---|
| X11 | `ximagesrc` | Supported when the plugin and display are available |
| Wayland | `xdg-desktop-portal` + PipeWire | Supported when the portal, compositor backend, and plugins are available |

## Desktop and distribution expectations

GNOME and KDE require their matching portal backend. wlroots compositors must
provide a compatible ScreenCast portal implementation. The initial packaging
baseline is Debian 12+ or Ubuntu 24.04+, but every release must record the
actual distribution, desktop, compositor, and dependency versions tested.

## Known limitations

- Window and region capture behavior depends on the desktop portal and current
  implementation scope; display capture is the primary validated path.
- PC audio is available only when the audio session exposes a monitor source.
- Hardware encoders and non-default codecs are not required for the MVP.
- A display or audio device disconnected during recording may make the current
  recording fail or require recovery.
- The Flatpak manifest is a reproducible build foundation, not a claim that
  every compositor or runtime version is already release-tested.

Report the exact environment when filing compatibility issues; “Linux” alone is
not enough to reproduce desktop capture behavior.
