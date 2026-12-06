# Support

Vellune is an open-source Linux desktop project. Support quality depends on
the desktop, compositor, audio session, codecs, and distribution packages
available on the host.

## Before opening an issue

1. Read [`README.md`](README.md) and [`docs/RELEASE-CHECKLIST.md`](docs/RELEASE-CHECKLIST.md).
2. Run the runtime check without `sudo`:

   ```sh
   ./install.sh --check
   python3 tools/check_desktop_runtime.py --strict
   ```

3. Record the distribution version, desktop environment, session type (`x11`
   or `wayland`), number of displays, installation method, and exact error.
4. Retry with a video-only recording to separate capture problems from audio
   routing problems.

## What to include in an issue

- Vellune version, commit, or package filename;
- distribution and architecture;
- GNOME, KDE, wlroots, or another desktop/compositor;
- X11 or Wayland;
- one or multiple displays and the selected scope;
- selected audio sources;
- the exact command and relevant terminal output; and
- whether the issue reproduces after restarting the desktop session.

Remove recording files, microphone samples, private filenames, and personal
data before posting. For suspected vulnerabilities, follow [`SECURITY.md`](SECURITY.md)
instead of opening a detailed public issue.

## Feature requests

Explain the user problem, the expected workflow, the platform constraints, and
whether the request changes permissions, network access, or local data
retention. A feature request is not a commitment to implement the feature.
