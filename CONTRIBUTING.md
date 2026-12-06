# Contributing to Vellune

Thanks for helping improve Vellune. Please read this file, [`SECURITY.md`](SECURITY.md),
and [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) before contributing.

## Development setup

The repository contains a dependency-light C++ core and a PyQt6/GStreamer
desktop application. Use a temporary build directory and keep build
parallelism small to avoid unnecessary memory pressure:

```sh
cmake -S . -B /tmp/vellune-build -DCMAKE_BUILD_TYPE=Debug
cmake --build /tmp/vellune-build --parallel 2
ctest --test-dir /tmp/vellune-build --output-on-failure
PYTHONPATH=app python3 -m unittest discover -s tests -p 'test_*.py'
```

For desktop work, install the runtime dependencies described in [`README.md`](README.md)
and run `./install.sh --check` from a real graphical session. Do not run the
recorder with `sudo`; the desktop portal and PipeWire session belong to the
logged-in user.

## Engineering expectations

- Preserve the local-first, permission-aware behavior.
- Keep video and audio queues bounded by both item count and bytes.
- Do not load a complete recording into memory.
- Prefer small, testable changes over speculative abstractions.
- Keep Wayland capture behind the supported desktop portal flow.
- Do not add network access, telemetry, uploads, or new permissions without a
  documented product and privacy review.
- Update user documentation, release notes, and support guidance when behavior
  or compatibility changes.

## Tests and checks

Add or update tests for changed behavior. At minimum, run the focused tests for
the affected layer and `git diff --check`. Real capture changes also require
manual validation on the relevant X11/Wayland and audio environments; headless
CI cannot prove desktop permission behavior.

## Pull requests

Pull requests should explain the problem, the approach, supported environments,
tests run, documentation changes, and any permission or data-flow impact. Keep
one coherent change per pull request where possible. Do not attach private
recordings or unredacted diagnostics.

Maintainers may request a design note for changes to capture backends, output
formats, permissions, packaging, or public APIs.
