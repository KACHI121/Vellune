## Summary

<!-- What problem does this change solve? -->

## Change type

- [ ] Bug fix
- [ ] Feature
- [ ] Documentation
- [ ] Packaging/release
- [ ] Security/privacy

## Verification

- [ ] `PYTHONPATH=app python3 -m unittest discover -s tests -p 'test_*.py'`
- [ ] CMake build and CTest
- [ ] `git diff --check`
- [ ] Real desktop validation, if capture/audio/portal behavior changed

## Safety review

- [ ] No recordings, credentials, tokens, or private diagnostics are included.
- [ ] No new network access, telemetry, upload, or permission was added without
      updating the privacy/security documentation.
- [ ] Memory and queue behavior remains bounded.

## Documentation

<!-- List README/docs/changelog/policy updates or explain why none are needed. -->
