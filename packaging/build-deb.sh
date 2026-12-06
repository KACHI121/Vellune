#!/bin/sh

set -eu

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
repo_root=$(CDPATH= cd -- "$script_dir/.." && pwd)
version=${VERSION:-0.1.0}
output_dir=${OUTPUT_DIR:-"$repo_root/dist"}
package_root=$(mktemp -d)
package_dir="$package_root/linux-screen-recorder"
output_path="$output_dir/linux-screen-recorder_${version}_all.deb"

if ! command -v dpkg-deb >/dev/null 2>&1; then
    printf '%s\n' "dpkg-deb is required to build the Debian package." >&2
    exit 1
fi

mkdir -p \
    "$package_dir/DEBIAN" \
    "$package_dir/usr/bin" \
    "$package_dir/usr/lib/linux-screen-recorder" \
    "$package_dir/usr/share/applications" \
    "$package_dir/usr/share/icons/hicolor/scalable/apps" \
    "$package_dir/usr/share/doc/linux-screen-recorder" \
    "$output_dir"

cp -R "$repo_root/app/screen_recorder" "$package_dir/usr/lib/linux-screen-recorder/"
cp "$script_dir/linux-screen-recorder-system" "$package_dir/usr/bin/linux-screen-recorder"
cp "$script_dir/linux-screen-recorder.desktop" "$package_dir/usr/share/applications/linux-screen-recorder.desktop"
cp "$script_dir/linux-screen-recorder.svg" "$package_dir/usr/share/icons/hicolor/scalable/apps/linux-screen-recorder.svg"
cp "$repo_root/README.md" "$package_dir/usr/share/doc/linux-screen-recorder/README.md"
cp "$repo_root/docs/RELEASE-CHECKLIST.md" "$package_dir/usr/share/doc/linux-screen-recorder/RELEASE-CHECKLIST.md"
sed "s/^Version: .*/Version: $version/" "$script_dir/debian/control" > "$package_dir/DEBIAN/control"
find "$package_dir/usr/lib/linux-screen-recorder" -type f -name '*.py[cod]' -delete
find "$package_dir/usr/lib/linux-screen-recorder" -type d -name __pycache__ -delete
chmod 755 "$package_dir/usr/bin/linux-screen-recorder"

dpkg-deb --build --root-owner-group "$package_dir" "$output_path" >/dev/null
printf '%s\n' "Built $output_path"
printf '%s\n' "Install with: sudo apt install \"$output_path\""
