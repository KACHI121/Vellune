# Architecture

## Layers

- `src/core/` contains the dependency-light C++ recording lifecycle and bounded
  frame queue primitives.
- `src/platform/` contains environment and capture-capability modeling.
- `app/screen_recorder/backend.py` owns the current PyQt/GStreamer capture
  orchestration, portal requests, audio discovery, output validation, and
  recovery behavior.
- `app/screen_recorder/main.py` owns the desktop UI, user consent flow,
  display selection, preferences, and recording status.
- `packaging/` contains the user installer, Debian package builder, desktop
  entry, icon, and Flatpak manifest.

## Capture flow

On X11, Vellune uses `ximagesrc` for the selected display bounds. On Wayland,
it requests a ScreenCast session through `xdg-desktop-portal`, receives the
PipeWire remote handle and selected stream metadata, and uses `pipewiresrc`.
Multiple selected Wayland streams are composited before encoding.

Audio branches use PulseAudio-compatible GStreamer sources exposed by the
PipeWire session. Microphone and system-audio branches can be mixed through
`audiomixer` when both are selected.

## Data and resource boundaries

The pipeline writes to a hidden `.webm.part` file while recording and atomically
moves it into the final output path only after the pipeline reaches EOS. Queue
limits are defined in `backend.py` and in the C++ queue. The implementation
must not retain an entire recording or use an unbounded producer queue.

## Permission boundary

The application asks for its own local consent before requesting screen or audio
features. On Wayland, the desktop portal remains authoritative. A denied or
cancelled portal request must result in an actionable failure and must not fall
back to an unsafe capture path.

## Extension points

Future capture backends should implement the same source-selection, lifecycle,
bounded-buffer, error-category, and output-validation contracts. New sources
must document their permission model, memory behavior, and platform matrix
before being added to the UI.
