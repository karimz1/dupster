#!/usr/bin/env bash
# Smoke test a packaged Dupster desktop app on a clean machine: nothing is
# installed first, the app must bring everything it needs.
#   bash packaging/smoke-gui.sh dist/gui/dupster-gui-linux-amd64.AppImage
#   bash packaging/smoke-gui.sh dist/gui/dupster-gui-darwin-arm64.dmg
set -euo pipefail
artifact="$1"
export QT_QPA_PLATFORM="${QT_QPA_PLATFORM:-offscreen}"

run() {
    echo "+ $*"
    local out
    out="$("$@" 2>&1)" || { echo "$out"; echo "FAILED: $*"; exit 1; }
    echo "$out"
    LAST_OUTPUT="$out"
}

case "$artifact" in
    *.dmg)
        mnt="$(mktemp -d)"
        hdiutil attach -nobrowse -readonly -mountpoint "$mnt" "$artifact" >/dev/null
        trap 'hdiutil detach "$mnt" >/dev/null || true' EXIT
        app="$(mktemp -d)/Dupster.app"
        ditto "$mnt/Dupster.app" "$app"   # like dragging it to Applications
        exe="$app/Contents/MacOS/Dupster"
        codesign --verify --deep "$app" && echo "Signature (ad-hoc) is valid"
        ;;
    *.AppImage)
        chmod +x "$artifact"
        exe="$artifact"
        # GitHub runners have no FUSE; users with FUSE run the file directly.
        export APPIMAGE_EXTRACT_AND_RUN=1
        ;;
    *) exe="$artifact" ;;
esac

run "$exe" --version
grep -q "Dupster [0-9]" <<<"$LAST_OUTPUT"
run "$exe" --self-test
grep -q "self-test passed" <<<"$LAST_OUTPUT"
run "$exe" gui "$HOME" --self-test

# On Linux also open a real X11 window (xcb), the platform most desktops use.
if [[ "$artifact" == *.AppImage ]] && command -v xvfb-run >/dev/null; then
    QT_QPA_PLATFORM=xcb run xvfb-run -a "$exe" --self-test
    grep -q "self-test passed (xcb)" <<<"$LAST_OUTPUT"
fi
echo "Smoke test passed for $(basename "$artifact")"
