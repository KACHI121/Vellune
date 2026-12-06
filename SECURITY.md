# Security Policy

## Scope

This policy covers the Vellune source code, packaging scripts, desktop files,
and official release artifacts in this repository.

Vellune is a local desktop recorder. Its sensitive operations are:

- requesting screen-sharing permission through the desktop portal on Wayland;
- reading the display through the X11 capture path when running on X11;
- reading microphone or system-audio sources after the user selects them; and
- writing recordings and recovery files to the user-selected local folder.

Vellune does not require an account, upload recordings, or make network
requests during normal recording and export. A recording is sensitive user
content; do not attach one to a public issue or pull request.

## Supported versions

Until the first stable release, the default branch is the supported version.
After stable releases, security fixes will normally target the latest release
line and the default branch. Older versions may be unsupported when their
runtime dependencies or desktop portals are no longer maintained.

## Reporting a vulnerability

Please use [GitHub private vulnerability reporting](https://github.com/KACHI121/Vellune/security/advisories/new)
when available. Include:

- the affected commit, tag, package, or installation method;
- the Linux distribution, desktop, session type, and relevant runtime versions;
- reproducible steps or a minimal proof of concept;
- the impact, including whether screen, audio, or local-file confidentiality
  is affected; and
- any mitigation you have already tested.

Do not include recordings, microphone samples, private paths, access tokens, or
other personal data. If private reporting is unavailable, open a public issue
with only the words "security report requested" and no vulnerability details;
maintainers will move the conversation to a private channel.

Maintainers aim to acknowledge a report within 7 calendar days, provide an
initial triage within 14 calendar days, and coordinate a fix or mitigation and
public disclosure with the reporter. These are targets, not a guarantee.

## Security expectations for contributors

- Never commit recordings, screenshots containing private content, credentials,
  portal tokens, machine-specific paths, or generated release secrets.
- Keep capture and audio buffers bounded; do not add unbounded queues or whole-
  recording in-memory processing.
- Preserve the desktop permission boundary. Do not add bypasses for Wayland or
  capture another session without the normal user and desktop consent flow.
- Treat output paths and external command arguments as untrusted input and keep
  subprocess calls argument-based rather than shell-evaluated.
- Document any new permission, sandbox allowance, network access, or telemetry
  before merging it.

## Release security checklist

Before publishing a release, maintainers should review the changed permission
surface, run the automated CI checks, inspect the package contents, verify
checksums/signatures, and confirm that no recordings or secrets are included.
