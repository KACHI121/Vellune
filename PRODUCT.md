# Vellune

## Product truth

Vellune is a local-first desktop tool for recording one display, a second display, or the combined desktop, with microphone audio, PC audio, both, or no audio. The first useful action is choosing a capture scope and seeing exactly what will be recorded. The app must be honest about desktop permissions and backend support, especially on Wayland.

## Primary user

Creators, educators, support engineers, and developers who need a dependable local recording without learning media pipelines or uploading their screen.

## Product promise

Choose the displays and audio sources, press Start, and receive a playable local video with clear feedback throughout the recording.

## Constraints

- Native Linux desktop application.
- Local-first; no account and no required network access.
- Wayland must use the supported desktop permission flow; never bypass it.
- X11 may use a compatible capture backend.
- Audio source availability varies by desktop and must be shown honestly.
- Frame and audio buffers must be bounded by bytes and item count.
