# Vellune

Product requirements document for a native, local-first Linux desktop screen recorder.

**Status:** Draft proposal
**Version:** 1.0
**Audience:** Product, design, engineering, QA, and release contributors
**Working title:** Vellune

## 1. Product Summary

Vellune is a privacy-first desktop application for capturing a screen, window, or selected region on Linux and saving the result as a standard video file.

The product should make recording feel as direct as taking a screenshot: choose what to capture, choose whether to include audio, start recording, and receive a usable file without an account, cloud upload, or complicated configuration.

The application targets creators, educators, support teams, developers, and everyday Linux users who need dependable local recordings for tutorials, bug reports, demonstrations, and team communication.

## 2. Problem Statement

Linux users often have to combine desktop capture tools, terminal commands, codecs, and audio configuration to produce a recording. Existing solutions may have one or more of these problems:

- They work on X11 but fail or behave inconsistently on Wayland.
- They expose technical encoder settings before a user can make a basic recording.
- They require an account or upload recordings to a third party.
- They make it unclear which monitor, window, microphone, or system-audio source is active.
- They fail silently when a portal permission, PipeWire session, codec, or disk condition is unavailable.
- They produce files that are too large, poorly synchronized, or difficult to share.

The product should hide Linux multimedia complexity while remaining transparent about permissions, sources, file location, and recording state.

## 3. Product Vision

Make high-quality screen recording on Linux simple, predictable, and private by default.

## 4. Goals

### 4.1 MVP goals

1. Record a full display, an application window, or a user-selected rectangular region.
2. Support both Wayland and X11 sessions.
3. Record microphone audio, system audio when the desktop exposes it, both, or neither.
4. Start and stop recording with an obvious, low-friction flow.
5. Save recordings locally in a common format with a predictable filename and location.
6. Provide clear recording status, elapsed time, active source, and audio state.
7. Recover gracefully from common failures such as denied permissions, unavailable sources, insufficient disk space, and interrupted sessions.
8. Keep the core application usable without an internet connection or user account.

### 4.2 Success metrics

The first release is successful when, on supported environments:

- At least 95% of test recordings start within 5 seconds of user confirmation.
- At least 95% of recordings stop cleanly and produce a playable file.
- At least 95% of recordings have audio/video start-time skew below 100 ms when audio is enabled.
- A user can complete a basic video-only recording in no more than four primary actions after opening the app.
- The app provides an actionable error message for 100% of intentionally injected MVP failure cases.
- The app performs no network requests during normal recording or export.
- Crash-free recording sessions reach at least 99% in release candidate testing.

### 4.3 Future goals

These are desirable but not required for the MVP:

- Camera overlay and webcam recording.
- Cursor highlighting, click indicators, and keystroke visualization.
- Annotations and drawing during recording.
- Pause/resume with reliable timestamp preservation.
- Lightweight trimming and clipping.
- Hotkey-driven recording.
- Multiple recording profiles.
- Optional upload integrations.
- Hardware encoder selection and advanced bitrate controls.

## 5. Non-Goals

The MVP will not:

- Provide live streaming to YouTube, Twitch, or another service.
- Upload, synchronize, or automatically share recordings.
- Require an online account, subscription, or telemetry opt-in.
- Replace a full video editor.
- Record protected content in a way that bypasses desktop or application security controls.
- Capture another user's desktop session without the normal desktop permission flow.
- Support mobile operating systems.
- Promise identical behavior across every Linux distribution, compositor, audio server, and hardware encoder.
- Include a built-in AI assistant or automatic transcription.

## 6. Anti-Goals and Failure Conditions

The product is considered unsuccessful even if it technically records video when it:

- Starts recording without clearly showing what is being captured.
- Captures audio without an obvious user choice or indication.
- Uploads data or phones home without explicit, visible consent.
- Produces an apparently successful recording that cannot be opened by a standard player.
- Makes Wayland users fall back to unsafe or undocumented capture methods.
- Hides a permission failure behind a generic "recording failed" message.
- Defaults to a setting that can unexpectedly create very large files or exhaust disk space.
- Adds advanced settings that make the basic flow harder to understand.

## 7. Target Users and Use Cases

### 7.1 Primary personas

**The educator or creator**

Needs to record a lesson, walkthrough, or software demonstration and share a predictable video file. Values quick setup, readable quality, and microphone clarity.

**The support engineer**

Needs to reproduce and explain a bug. Values region/window capture, system audio, explicit file paths, and reliable output more than visual effects.

**The developer**

Needs to capture a bug, terminal session, or UI behavior. Values keyboard shortcuts, low overhead, clear diagnostics, and behavior that works on Wayland.

**The everyday desktop user**

Needs to make a one-off recording without learning codecs, audio servers, or command-line flags.

### 7.2 Core jobs to be done

- "Record this application window and send the file to a teammate."
- "Record the part of my screen where the bug appears, including my narration."
- "Capture a short tutorial with system audio but no microphone."
- "Tell me why recording cannot start and what I should do next."
- "Let me find the recording I just made without searching the filesystem."

## 8. Product Principles

1. **Local by default:** Recording data stays on the device unless the user explicitly exports or shares it.
2. **Permission-aware:** The app explains platform permission prompts and never pretends a denied source is active.
3. **Simple first:** Basic recording choices are visible; advanced controls are progressive disclosure.
4. **Observable state:** The user can always tell whether recording is armed, active, paused, stopping, or failed.
5. **Portable output:** The default output should work in common desktop players and browsers.
6. **Graceful degradation:** If a source or encoder is unavailable, the user gets a safe alternative or actionable guidance.
7. **Respectful resource use:** The app protects the user from accidental high bitrate, huge files, and unbounded background work.

## 9. Scope and Release Strategy

### 9.1 MVP release

The MVP consists of one desktop application with:

- A recording setup window.
- A native desktop capture flow for Wayland and X11.
- Display, window, and region capture.
- Microphone and system-audio source selection.
- Start, stop, and cancel behavior.
- Recording status indicator.
- Local file save and recent-recording handoff.
- Basic settings for output folder, format, quality preset, and countdown.
- Diagnostics view for capture and encoder errors.

### 9.2 Post-MVP release candidates

After the MVP is stable, prioritize in this order:

1. Pause/resume and global hotkeys.
2. Webcam overlay and cursor/click effects.
3. Trim/export workflow.
4. Recording profiles and advanced quality controls.
5. Optional sharing integrations.

## 10. User Experience Requirements

### 10.1 Setup screen

The initial screen should expose only decisions needed to start a recording.

Suggested layout:

```text
Vellune

Capture
  [ Display v ]   [ Select source ]

Audio
  [ ] Microphone     [ ] System audio
  Microphone: [ Default microphone v ]

Quality
  [ Balanced v ]     Format: WebM

Save to: ~/Videos/Screen Recordings     [Change]

                          [ Start recording ]
```

Requirements:

- Capture mode must be explicit: Display, Window, or Region.
- A source preview or source label must be shown once selected.
- Audio checkboxes must default to off unless the user explicitly opts in during onboarding or changes the setting.
- The app must show the selected display/window/region before recording begins.
- If the selected source is no longer available, the app must require reselection rather than silently switching sources.
- The Start button must be disabled until all required choices are valid.
- A first-run explanation may explain Wayland permissions, but it must not replace the system permission prompt.

### 10.2 Source selection

The source picker must:

- List connected displays with human-readable names and resolution.
- List capturable application windows when the desktop portal provides them.
- Support drawing a rectangular region after the user starts region selection.
- Display a clear empty state when no source is available.
- Preserve the user's last valid source where the platform allows it.
- Revalidate the source immediately before recording starts.

### 10.3 Recording state

When recording, the user must see a compact, always-available status surface such as a panel indicator, tray item, or floating control, depending on desktop environment capabilities.

It must show:

- Recording indicator.
- Elapsed duration.
- Active capture mode or source name.
- Audio indicators for microphone and system audio.
- Stop control.

The status surface must not obscure the selected capture region unless the user intentionally places it there. The product must provide a safe way to stop recording even if the main window is hidden.

### 10.4 Stop and completion

After Stop:

1. The UI changes to "Finalizing" and prevents duplicate stop commands.
2. The recorder flushes the encoder and closes the output file.
3. The app validates that the file exists and has a non-zero duration.
4. The completion view shows filename, duration, size, and save location.
5. The user can open the file, reveal it in the file manager, start another recording, or dismiss.

If finalization fails, the app must retain any recoverable file and explain where it is located.

### 10.5 Settings

MVP settings:

- Output folder.
- File format/container.
- Quality preset: Small, Balanced, High.
- Frame rate preset: 30 fps or 60 fps where supported.
- Countdown: Off, 3 seconds, or 5 seconds.
- Whether to show the completion view.
- Whether to remember the last source and audio choices.

Advanced settings should be hidden behind an "Advanced" section and are not required for the first release.

### 10.6 Error messages

Errors must answer three questions: what happened, what it means, and what the user can do.

Example:

```text
Screen sharing permission was not granted.

Your desktop did not approve the selected screen. Choose a source again and
allow screen sharing when prompted.

[Choose source] [Open diagnostics]
```

The app must distinguish at least:

- Permission denied or cancelled.
- No display/window/region source available.
- Microphone unavailable.
- System-audio source unavailable.
- Encoder unavailable.
- Output folder not writable.
- Insufficient disk space.
- Source disconnected during recording.
- Unexpected capture or finalization failure.

## 11. Functional Requirements

### FR-1: Application launch

- The application launches without network access.
- The setup screen loads within 2 seconds on a supported reference machine after process start, excluding desktop permission dialogs.
- The application detects whether the current session is Wayland or X11 and selects the appropriate capture path.
- The application displays a support status if the current environment is untested or unsupported.

### FR-2: Capture modes

- The user can select one full display.
- The user can select one application window when supported by the session.
- The user can select one rectangular region.
- The MVP records one video source at a time.
- The selected source is immutable during a recording.

### FR-3: Audio

- The user can record video only.
- The user can record microphone only.
- The user can record system audio only when the desktop exposes a compatible monitor/source.
- The user can record microphone and system audio together.
- The app displays the selected audio source names.
- The app provides a preflight level indicator or source test before recording where technically available.
- Audio failure must not silently produce a video-only file when audio was explicitly selected; the app must either stop before recording or clearly notify the user and require confirmation.

### FR-4: Recording lifecycle

- The app supports Idle, Preparing, AwaitingPermission, Recording, Stopping, Finalizing, Completed, and Error states.
- Start is idempotent while the app is Preparing or AwaitingPermission.
- Stop is idempotent while Stopping or Finalizing.
- Cancel before capture begins returns to setup without creating a recording.
- An abnormal process exit triggers recovery behavior on next launch when a temporary recording exists.

### FR-5: Output

- The default output is a widely supported container and codec combination.
- The default output filename includes a safe timestamp, for example `Screen Recording 2026-12-05 14-30-00.webm`.
- Filenames are sanitized for the local filesystem.
- The app never overwrites an existing recording without explicit confirmation.
- The user can choose an output folder.
- The app checks folder writability and available space before recording.
- The app records to a temporary file and atomically moves or renames it after successful finalization where supported.

### FR-6: Recent recordings

- The completion view shows the latest recording.
- The app may show a small local recent-recordings list, limited to metadata and paths.
- Recent metadata must not be uploaded.
- Missing files are shown as unavailable and can be removed from the list.

### FR-7: Diagnostics

- The app exposes a diagnostics view with session type, desktop environment, portal availability, PipeWire availability, selected source, encoder, output path, and recent error category.
- Diagnostics must redact sensitive data such as usernames where possible and must not include audio/video content.
- The user can copy diagnostics to the clipboard.
- Diagnostic logging is disabled or minimized by default and must not contain raw audio/video frames.

## 12. Technical Direction

### 12.1 Recommended implementation

Use a native C++ application with Qt 6/QML for the user interface, PipeWire and the XDG Desktop Portal for modern Linux screen capture, and FFmpeg or GStreamer for media encoding and muxing.

This is the primary recommendation because it provides direct access to the Linux desktop stack, mature multimedia components, native desktop integration, and a path to good performance on both X11 and Wayland.

Rust may be used for the capture/recording engine if the implementation team has strong Rust expertise, but the integration boundary must remain stable and the MVP must not depend on experimental compositor-specific APIs.

### 12.2 Layered architecture

```text
Qt/QML UI
   |
Application coordinator and state machine
   |
Capture abstraction
   |-- Wayland: XDG Desktop Portal + PipeWire
   |-- X11: X11 capture path through supported multimedia backend
   |
Audio source abstraction
   |-- PipeWire/PulseAudio-compatible sources where exposed
   |
Media pipeline
   |-- Video frames + audio samples
   |-- Timestamping and synchronization
   |-- FFmpeg or GStreamer encoding/muxing
   |
Local filesystem and diagnostics
```

### 12.3 Capture abstraction

The recorder must not make the UI aware of compositor-specific APIs. Define a capture interface that exposes:

- Session capabilities.
- Enumerated sources.
- Source selection.
- Permission request lifecycle.
- Video stream delivery.
- Stream dimensions and frame rate.
- Disconnect and error events.
- Stop and cleanup.

The Wayland path should use the desktop portal and PipeWire negotiation. The app must not attempt to bypass the portal with unsupported direct compositor access.

The X11 path should use a supported screen/window capture backend and share the same downstream timestamping, encoding, and file finalization code.

### 12.4 Media pipeline

The pipeline must:

- Normalize incoming video frames into a format accepted by the selected encoder.
- Capture or receive audio samples at a stable sample rate.
- Use a monotonic clock for internal timing.
- Preserve audio/video synchronization through buffering and backpressure.
- Handle dropped frames without corrupting the container.
- Flush encoders and write a playable trailer on normal stop.
- Expose pipeline health metrics to the coordinator.

Default MVP quality targets:

- 1920x1080 maximum output on the Balanced preset where source and hardware allow it.
- 30 fps default.
- H.264 video with AAC audio in MP4 when the required encoder is available.
- A documented fallback container/codec path if the default encoder is unavailable.
- Quality presets that produce sensible bitrate and file-size behavior without requiring manual bitrate input.

The exact codec and licensing distribution strategy must be confirmed before packaging. The product must not ship an encoder or binary whose license obligations are not understood.

### 12.5 State machine

The application coordinator must make the recording lifecycle explicit:

```text
Idle
  -> Preparing
  -> AwaitingPermission
  -> Recording
  -> Stopping
  -> Finalizing
  -> Completed

Preparing/AwaitingPermission/Recording -> Error
Recording -> Stopping -> Error
Error -> Idle
Completed -> Idle
```

Each state must define allowed user actions, cleanup behavior, and whether a temporary file exists.

### 12.6 Persistence

MVP persistence is local and minimal:

- User preferences stored in the platform-appropriate configuration location.
- Recent recordings stored as metadata only, with bounded retention.
- No database is required for the MVP.
- Temporary files are stored in a user-writable temporary directory and cleaned after success or recovery.

## 13. Privacy and Security Requirements

- No network connection is required for recording, encoding, saving, or playback handoff.
- The app must not collect telemetry by default.
- Any future telemetry must be opt-in, documented, and disabled in offline builds.
- Screen and audio permissions must be requested through the desktop's supported permission mechanism.
- The app must not persist raw frames, audio samples, or thumbnails beyond the user's recording files unless explicitly enabled by a future feature.
- Logs must not include secrets, full environment dumps, or raw media.
- File paths shown in diagnostics should redact the home directory when the user copies diagnostics, unless the user chooses a full report.
- The app must use safe filesystem APIs and must not follow arbitrary symlinks when selecting or creating an output path without user intent.
- A recording stopped by a user action must be finalized before the app reports success.

## 14. Performance and Resource Requirements

Reference baseline: a modern quad-core Linux desktop with 16 GB RAM and integrated graphics, using a supported Wayland or X11 session.

- Idle memory target: below 150 MB resident memory.
- Recording memory target: below 300 MB resident memory for a 1080p recording, excluding codec-managed buffers.
- UI remains responsive while recording and finalizing.
- CPU usage should be measured per preset; Balanced 1080p30 must remain usable on the reference baseline while avoiding unnecessary frame duplication.
- The app must warn before starting if estimated free disk space is unlikely to hold the requested recording.
- The app must handle at least 2 hours of continuous recording in an endurance test without timestamp drift that makes audio/video visibly unusable.
- The app must not keep the entire recording in memory.

## 15. Compatibility Matrix

The release process must test at least:

| Area | Required coverage |
|---|---|
| Session | Wayland and X11 |
| Desktop | GNOME and KDE Plasma |
| Distribution | At least one Ubuntu/Debian-family and one Fedora-family distribution |
| Source | Full display, window, and region |
| Audio | No audio, microphone, system audio, both |
| Output | Writable local folder, invalid folder, low-disk condition |
| Hardware | Integrated graphics and one discrete-GPU configuration where available |
| Display | Single monitor and multi-monitor |
| Permissions | Allow, deny, cancel, and source disconnect |
| Duration | Short smoke recording and long endurance recording |

The exact version matrix is a release decision and must be recorded in the support policy before public distribution.

## 16. Analytics and Observability

There is no remote analytics requirement for the MVP.

Local diagnostics should capture:

- Application version.
- Build and packaging type.
- Session type and desktop environment.
- Capture backend selected.
- Source dimensions and requested frame rate.
- Audio source categories, not raw audio.
- Encoder and container selection.
- State transitions and categorized failures.
- Recording duration, output size, and dropped-frame count.

Diagnostics must be bounded, local, and user-visible when troubleshooting.

## 17. Testing Strategy

### 17.1 Unit tests

- State-machine transition rules.
- Filename generation and collision handling.
- Output path validation.
- Preference serialization and migration.
- Error-category mapping.
- Timestamp and duration calculations.
- Disk-space estimation.

### 17.2 Component tests

- Capture backend source enumeration using fakes.
- Portal permission success, denial, and cancellation.
- PipeWire stream connection and disconnect handling.
- Audio/video synchronization with deterministic test streams.
- Encoder startup, flush, and failure behavior.
- Temporary-file recovery.

### 17.3 End-to-end tests

- Full display recording on Wayland.
- Window recording on Wayland where supported.
- Region recording on Wayland.
- Equivalent capture modes on X11.
- Microphone and system-audio combinations.
- Stop, finalization, file validation, and open/reveal actions.
- App restart after an interrupted recording.

### 17.4 Manual QA

Manual testing is required for compositor permission UX, visual source selection, multi-monitor layouts, audio-device changes, suspend/resume, display hot-plugging, lock-screen behavior, and long recordings.

### 17.5 Output validation

Every automated recording test must validate more than process exit:

- File exists.
- File size is greater than zero.
- Container metadata is readable.
- Duration is within an expected tolerance.
- Video stream is present when requested.
- Requested audio streams are present when recording succeeds.
- The file can be decoded by at least one independent standard media tool.

## 18. Packaging and Distribution

The MVP should support one reproducible development build and at least one user-facing Linux package format. Package selection should prioritize desktop integration and dependency compatibility.

Candidate distribution formats:

- Flatpak for sandboxed desktop permissions and broad distribution.
- Native packages for the initially supported distributions.
- AppImage only if its multimedia and portal behavior is validated; it should not be assumed to solve host codec or permission differences.

Packaging must document:

- Required portals and PipeWire components.
- Supported desktop environments.
- Codec and license obligations.
- Hardware acceleration requirements, if any.
- How users can collect diagnostics.

## 19. Milestones

### Milestone 0: Feasibility spike

- Prove display capture through the Wayland portal and PipeWire.
- Prove X11 capture.
- Produce a short playable file with video only.
- Confirm audio source enumeration and one microphone path.
- Record distribution, compositor, dependency, and licensing constraints.

Exit criteria: a command-line or minimal UI prototype can capture and finalize a playable 30-second recording on one Wayland and one X11 environment.

### Milestone 1: Recording engine

- Implement capture and audio abstractions.
- Implement media pipeline and state machine.
- Add output validation and recovery.
- Add automated component tests.

Exit criteria: deterministic tests cover normal start/stop and injected failures.

### Milestone 2: Desktop UI

- Implement setup, source selection, audio choices, settings, recording status, completion, and diagnostics screens.
- Connect UI to the engine without compositor-specific logic in QML.

Exit criteria: a user can complete the core recording flow without terminal commands.

### Milestone 3: Compatibility and packaging

- Validate the support matrix.
- Package the application.
- Test permission flows, multi-monitor behavior, disk failures, and long recordings.
- Finalize user-facing support documentation.

Exit criteria: release candidate meets the success metrics and has no known data-loss issue in the MVP flow.

### Milestone 4: Public MVP

- Publish the support matrix and installation instructions.
- Ship diagnostics collection guidance.
- Monitor only locally reported failures unless an explicitly opt-in future mechanism is introduced.

## 20. Risks and Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Wayland portal behavior differs by compositor | Source selection or capture may fail on some desktops | Test GNOME and KDE separately; keep capture backend behind an abstraction; report capability gaps clearly |
| System audio is not exposed consistently | Users may expect audio that the host cannot provide | Enumerate only available sources; label system audio as desktop-dependent; provide diagnostics |
| Codec availability or licensing complexity | Packaging or distribution may be blocked | Decide codec strategy during Milestone 0; validate licenses before shipping binaries |
| Hardware acceleration varies | Performance differs by GPU and driver | Ship software fallback; measure presets on reference hardware; avoid making hardware encoding an MVP dependency |
| Long recordings expose drift or file corruption | Loss of user work | Use monotonic timestamps, bounded buffering, periodic health checks, recovery files, and endurance tests |
| Disk fills during recording | Finalization may fail and data may be lost | Preflight disk estimate, runtime low-space warning, temporary-file recovery, clear error state |
| Portal permission is denied or cancelled | Recording cannot start | Distinguish cancellation from failure and guide the user to retry |
| Audio device changes during recording | Missing or broken audio stream | Detect source disconnects; warn immediately; define whether recording stops or continues video-only based on explicit product policy |

## 21. Open Decisions for Implementation

These decisions should be resolved during the feasibility spike, not guessed in the UI:

1. Use C++/Qt for the full application or Rust for the engine with a Qt frontend.
2. Use FFmpeg, GStreamer, or a hybrid based on packaging, licensing, and pipeline reliability.
3. Choose the exact default container/codec combination for every supported distribution.
4. Define whether a microphone disconnect stops recording, continues silently, or prompts the user.
5. Define the cross-desktop status surface for environments without a system tray.
6. Define the recovery-file format and retention period.
7. Define the first public distribution format and supported distribution versions.
8. Decide whether the MVP includes a global hotkey; it is intentionally not required for the first core flow.

## 22. MVP Acceptance Criteria

The MVP is ready for release when all of the following are true:

- A user can select display, window, or region capture on supported Wayland and X11 environments.
- The app requests and handles screen-sharing permission through the supported desktop flow.
- The user can choose microphone, system audio, both, or no audio.
- The app clearly shows the active recording state and offers a stop action outside the main setup window.
- A normal stop produces a playable local file with correct duration and requested streams.
- Duplicate filenames are never silently overwritten.
- Insufficient disk space, unwritable output paths, denied permission, missing sources, encoder failure, and source disconnect each produce an actionable result.
- An interrupted recording leaves either a recoverable file or a clear explanation that no usable file could be recovered.
- The app completes a 30-minute endurance recording on each release-target environment without fatal error or unacceptable audio/video drift.
- No network access is needed for the complete MVP recording flow.
- Automated tests cover state transitions, path handling, output validation, and representative capture/encoding failures.
- Packaging documentation accurately states supported environments and dependencies.

## 23. Recommended First Build Order

1. Build a command-line feasibility prototype for Wayland portal + PipeWire capture.
2. Add X11 capture behind the same capture interface.
3. Add a minimal video-only encoder and file validator.
4. Add microphone and system-audio paths with synchronization tests.
5. Add the explicit recording state machine and recovery behavior.
6. Build the Qt/QML setup and status UI.
7. Add packaging, diagnostics, and compatibility testing.

This order reduces the largest platform risk before significant UI work and gives the team a playable artifact early.
