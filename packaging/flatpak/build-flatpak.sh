#!/bin/sh

set -eu

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
repo_root=$(CDPATH= cd -- "$script_dir/../.." && pwd)
manifest="$script_dir/io.github.kachi.LinuxScreenRecorder.yml"
build_dir=${BUILD_DIR:-"$repo_root/.flatpak-build"}
repo_dir=${REPO_DIR:-"$repo_root/.flatpak-repo"}
output_path=${OUTPUT_PATH:-"$repo_root/dist/linux-screen-recorder.flatpak"}

if ! command -v flatpak-builder >/dev/null 2>&1; then
    printf '%s\n' "flatpak-builder is required. Install it from your distribution before building." >&2
    exit 1
fi
if ! command -v flatpak >/dev/null 2>&1; then
    printf '%s\n' "flatpak is required. Install it from your distribution before building." >&2
    exit 1
fi

mkdir -p "$(dirname -- "$output_path")"
flatpak-builder --user --force-clean --install-deps-from=flathub --repo="$repo_dir" "$build_dir" "$manifest"
flatpak build-bundle "$repo_dir" "$output_path" io.github.kachi.LinuxScreenRecorder
printf '%s\n' "Built $output_path"
printf '%s\n' "Install with: flatpak --user install \"$output_path\""
