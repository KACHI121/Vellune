#!/bin/sh

set -eu

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
repo_root=$(CDPATH= cd -- "$script_dir/.." && pwd)
artifact=${1:-"$repo_root/dist/linux-screen-recorder_0.1.0_all.deb"}

if [ ! -f "$artifact" ]; then
    printf '%s\n' "Artifact not found: $artifact" >&2
    printf '%s\n' "Build it first with ./packaging/build-deb.sh" >&2
    exit 1
fi

sha256sum "$artifact" > "$artifact.sha256"
printf '%s\n' "Wrote $artifact.sha256"

if [ -n "${GPG_KEY:-}" ]; then
    if ! command -v gpg >/dev/null 2>&1; then
        printf '%s\n' "GPG_KEY was provided but gpg is not installed." >&2
        exit 1
    fi
    gpg --batch --local-user "$GPG_KEY" --armor --detach-sign --output "$artifact.asc" "$artifact"
    printf '%s\n' "Wrote $artifact.asc"
else
    printf '%s\n' "No GPG_KEY provided; create a detached signature with GPG_KEY=<key-id> $0"
fi
