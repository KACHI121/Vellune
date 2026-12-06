# Privacy Notice

**Effective date:** 2026-12-06

Vellune is designed to record locally on Linux. This notice describes the
current repository implementation; it is not a promise about future optional
integrations.

## What Vellune processes

When you choose to record, Vellune may process:

- pixels from the selected display(s), window, or capture region;
- microphone audio when microphone capture is enabled;
- system or PC audio when a compatible monitor source is selected;
- display names, geometry, and session type to present source choices; and
- local preferences such as output folder, recording profile, and permission
  acknowledgements.

Recordings are written to the local output folder chosen in the application.
Interrupted recordings may remain as local recovery files so that user work is
not silently discarded.

## What Vellune does not do

The current application does not require an account, upload recordings, embed
remote analytics, or send telemetry during normal recording, export, or local
validation. It does not use a Vellune-hosted server.

The application may invoke local desktop services such as `xdg-desktop-portal`,
PipeWire/PulseAudio, GStreamer, and the X11 display server. Those services are
controlled by the operating system and desktop session, not by a Vellune cloud
backend.

## Permissions and sandboxing

On Wayland, screen capture is requested through the desktop's screen-cast
portal. The desktop system dialog is authoritative; Vellune cannot safely or
intentionally bypass it. Microphone and PC-audio choices are explicit in the
application and may also be subject to desktop or audio-session policy.

The Flatpak manifest currently requests Wayland/X11 display sockets, PulseAudio,
DRI, the desktop portal, and access to the user's Videos directory. The native
installer runs as the logged-in user and writes under the user's local data and
chosen output directories.

## Retention and deletion

Vellune does not maintain a remote copy of recordings. To delete a recording,
delete it from the output folder using the file manager or shell. To remove
local preferences and remembered permission choices, use the desktop settings
location for the Qt application settings or remove the
`LinuxScreenRecorder` settings entry after closing the application. That
namespace is retained so a Vellune upgrade does not silently discard existing
recording preferences.

## Changes

Any future network, sharing, analytics, cloud, or telemetry feature must be
opt-in, documented before release, and covered by an updated privacy notice.

Questions or privacy concerns can be raised privately through the security
reporting path in [`SECURITY.md`](SECURITY.md).
