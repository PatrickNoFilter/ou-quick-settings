#!/bin/sh
# Smoke checks for ou-quick-settings sources and its generated package.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$ROOT"

python3 -m py_compile control_panel.py
for icon in wifi wifi-off bluetooth ethernet speaker speaker-muted headphones display tray; do
    [ -f "assets/white/$icon.svg" ] || { echo "missing icon: $icon" >&2; exit 1; }
done
python3 tests/test_sink_parsing.py
python3 tests/test_card_parsing.py
python3 tests/test_default_sink_fallback.py
python3 tests/test_startup_volume.py

version=$(sed -n 's/^\*\*Version:\*\* //p' README.md | head -1)
[ -n "$version" ] || { echo "README version missing" >&2; exit 1; }
script_version=$(sed -n 's/^VERSION="\${1:-\([^}]*\)}"/\1/p' packaging/build_deb.sh | head -1)
[ "$script_version" = "$version" ] || {
    echo "build_deb.sh default $script_version != README $version" >&2
    exit 1
}

grep -q '^Exec=/opt/ou-control-panel/launch.sh$' ou-quick-settings.desktop || {
    echo "root desktop file must use the ISO /opt launcher path" >&2
    exit 1
}

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT INT TERM
OUT="$tmp" STAGE="$tmp/stage" PKGDIR=/opt/ou-control-panel \
    sh packaging/build_deb.sh "$version" >/dev/null
deb="$tmp/ou-quick-settings_${version}_all.deb"
dpkg-deb -x "$deb" "$tmp/root"
exec_line=$(sed -n 's/^Exec=//p' \
    "$tmp/root/usr/share/applications/ou-quick-settings.desktop" 2>/dev/null || true)
[ "$exec_line" = "/opt/ou-control-panel/launch.sh" ] || {
    echo "generated launcher Exec is '$exec_line', expected /opt/ou-control-panel/launch.sh" >&2
    exit 1
}
echo "OK: syntax, version $version and launcher path"
