# Recorder Surface Brief

Mode: Operate
Audience: Linux users recording a screen for a tutorial, bug report, or demonstration
Task: Choose displays and audio sources, then start a local recording
Constraints: Native desktop window, no account, no required network, X11 and Wayland portal backends, bounded local recording

## Direction contract

THESIS: The first screen is a scope decision, not a settings dump; the monitor map proves the recording boundary before the user commits.

OWN-WORLD: Warm white canvas, graphite navigation rail, blue selection, teal audio state, coral recording state, compact platform typography, and full-border surfaces with quiet depth.

STORY: The user sees which displays exist, chooses primary, second, or all, confirms microphone and PC audio independently, and receives an honest explanation when the desktop cannot provide a source.

FIRST VIEWPORT: The rail names Capture and Preferences; the main column begins with “What should be recorded?”, then a monitor map and scope controls, followed by the audio summary and a bottom action row with Start recording as the dominant control.

FORM: Native desktop workbench, code-led, seed: none (unavailable); signature interaction is the monitor map changing in place as the capture scope changes.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance

## Acceptance checks

- A second display is detected and named when exposed by Qt.
- Second-display-only and both-display choices are disabled or explained when unavailable.
- Microphone, PC audio, both, and no-audio choices are visible in the audio dialog.
- The exact selected scope remains visible before Start.
- The preferences surface exposes bounded quality, device, appearance, and focused-app shortcut defaults.
- Active recordings name the selected scope and audio sources, while exposing elapsed time, written bytes, free space, and dropped-frame count.
- Recording, unavailable, permission, error, and completed states have text labels.
- Keyboard focus and reduced-motion behavior are preserved.
