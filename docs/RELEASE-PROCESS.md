# Release Process

## Prepare

1. Review the changes, `CHANGELOG.md`, [`SECURITY.md`](../SECURITY.md), and
   [`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md).
2. Update the version in `pyproject.toml`, Debian metadata, release scripts,
   and user-facing documentation as needed.
3. Run the Python and C++ test suites and `git diff --check`.
4. Run the real-desktop matrix in [`RELEASE-CHECKLIST.md`](RELEASE-CHECKLIST.md)
   on every release-target session.
5. Build the Debian package and, when supported, the Flatpak artifact.
6. Inspect package contents for recordings, credentials, build caches, and
   unexpected permissions.

## Verify artifacts

```sh
./packaging/build-deb.sh
./packaging/create-release-artifacts.sh
dpkg-deb --info dist/linux-screen-recorder_*.deb
```

If signing, set `GPG_KEY` to a local key identifier. Never commit a private
key. Publish the checksum and signature next to the release artifact.

## Publish

1. Update the changelog and create a signed or annotated Git tag.
2. Push the tag and create a GitHub release with installation instructions,
   checksums, supported environments, and known limitations.
3. Attach only intended release artifacts and notices.
4. Monitor issues and security reports after publication.

Do not publish a release solely because a package built successfully; desktop
portal permissions, audio routing, multi-display behavior, and playable output
require real-session verification.
