# Vellune Flatpak build

The Flatpak manifest uses the KDE runtime and the official Riverbank PyQt BaseApp. It grants only Wayland/X11, PulseAudio, DRI, the desktop portal, and the user's Videos folder. Screen sharing still goes through the XDG desktop portal.

The local source manifest is intended for the first reproducible build from this checkout. Before submitting to Flathub, replace the directory source with a tagged, reviewable source archive or Git source and use the final project-owned reverse-DNS application ID.

Install Flatpak and `flatpak-builder`, then run:

```sh
./packaging/flatpak/build-flatpak.sh
flatpak --user install ./dist/linux-screen-recorder.flatpak
flatpak run io.github.kachi.LinuxScreenRecorder
```

Build this manifest on a host with Flatpak, the supported KDE 6.11 runtime/SDK, the matching PyQt BaseApp, and the required GStreamer plugins available. Verify GNOME, KDE, and wlroots portal behavior before publishing.
