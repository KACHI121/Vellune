# Licensing and Distribution

## Project source

Vellune source code and project-authored SVG assets are released under the MIT
License in [`LICENSE`](../LICENSE), unless a file or notice states otherwise.

## Runtime dependencies

The PyQt6/GStreamer desktop application uses third-party libraries supplied by
the host system or Flatpak runtime. Those libraries retain their own licenses.
Read [`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md) and the license files
installed with the target distribution before redistributing binaries.

In particular, the licensing choice for the PyQt6 binding must be compatible
with the way a distributor packages and distributes the combined application.
This repository does not include a commercial Qt license and does not grant
one.

## Generated font

`branding/fonts/Vellune.otf` is a generated branding asset supplied by the
project maintainer. It is intentionally called out separately because a font
generator's terms may differ from the source-code license. Confirm those terms
before using the font in a separate product or publishing it through another
store.

## Package metadata

Native packages should ship the root license, relevant notices, and the
distribution's license files for runtime dependencies. Release artifacts must
include checksums, and signed artifacts should publish the verification key
through a trusted project channel.
