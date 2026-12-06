#!/bin/sh

set -eu

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
data_root="${XDG_DATA_HOME:-${HOME}/.local/share}"
bin_root="${XDG_BIN_HOME:-${HOME}/.local/bin}"
app_root="${data_root}/linux-screen-recorder"
applications_root="${data_root}/applications"
icons_root="${data_root}/icons/hicolor/scalable/apps"

check_runtime() {
    python3 - <<'PY'
import gi
from PyQt6 import QtCore
gi.require_version("Gst", "1.0")
from gi.repository import Gst
Gst.init(None)
required = ("ximagesrc", "pipewiresrc", "pulsesrc", "vp8enc", "vorbisenc", "webmmux", "compositor", "videoscale", "playbin")
missing = [name for name in required if Gst.ElementFactory.find(name) is None]
if missing:
    raise SystemExit("Missing GStreamer plugins: " + ", ".join(missing))
print("Python, PyQt6, PyGObject, and required GStreamer plugins are available.")
PY
    portal_path=$(command -v xdg-desktop-portal 2>/dev/null || true)
    if [ -z "$portal_path" ] && [ ! -x /usr/libexec/xdg-desktop-portal ] && [ ! -x /usr/lib/xdg-desktop-portal ]; then
        printf '%s\n' "Warning: xdg-desktop-portal was not found. Wayland capture needs it."
    fi
    if ! command -v wpctl >/dev/null 2>&1; then
        printf '%s\n' "Warning: wpctl was not found. Audio source detection will be unavailable."
    fi
    if ! command -v pactl >/dev/null 2>&1; then
        printf '%s\n' "Warning: pactl was not found. The default audio devices will still be used."
    fi
}

if [ "${1:-}" = "--check" ]; then
    check_runtime
    exit 0
fi

mkdir -p "$app_root" "$bin_root" "$applications_root" "$icons_root"
cp -R "$script_dir/app/screen_recorder" "$app_root/"
cp "$script_dir/packaging/linux-screen-recorder" "$bin_root/linux-screen-recorder"
awk -v launcher="$bin_root/linux-screen-recorder" \
    '/^Exec=/ { print "Exec=\"" launcher "\""; print "TryExec=\"" launcher "\""; next } /^TryExec=/ { next } { print }' \
    "$script_dir/packaging/linux-screen-recorder.desktop" > "$applications_root/linux-screen-recorder.desktop"
cp "$script_dir/packaging/linux-screen-recorder.svg" "$icons_root/linux-screen-recorder.svg"
chmod 755 "$bin_root/linux-screen-recorder"

printf '%s\n' "Installed Vellune to $app_root"
printf '%s\n' "Launcher: $bin_root/linux-screen-recorder"
printf '%s\n' "Run './install.sh --check' to verify the capture runtime."
if [ "${XDG_BIN_HOME:-}" = "" ]; then
    printf '%s\n' "Add $bin_root to PATH if the launcher is not found from your desktop menu."
fi
