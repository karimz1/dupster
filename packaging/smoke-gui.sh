#!/usr/bin/env bash
# Smoke test a packaged Dupster desktop app on a clean machine: nothing is
# installed first, the app must bring everything it needs.
#   bash packaging/smoke-gui.sh APP [CLI_BINARY]
#   APP: dupster-gui-linux-*.AppImage or dupster-gui-darwin-*.dmg
#   CLI_BINARY (optional): the terminal app, scanned with --export-json
# Screenshots go to $SHOTS (default: ./smoke-screenshots).
set -euo pipefail
artifact="$1"
cli="${2:-}"
export QT_QPA_PLATFORM="${QT_QPA_PLATFORM:-offscreen}"
SHOTS="${SHOTS:-$PWD/smoke-screenshots}"
mkdir -p "$SHOTS"
tag="${SHOT_TAG:-$(uname -s | tr '[:upper:]' '[:lower:]')-$(uname -m)}"

run() {
    echo "+ $*"
    local out
    out="$("$@" 2>&1)" || { echo "$out"; echo "FAILED: $*"; exit 1; }
    echo "$out"
    LAST_OUTPUT="$out"
}

# Three groups of duplicates plus a unique file, in folders with spaces and
# non-ASCII names, like real ones.
data="$(mktemp -d)/Test Photos äöü 照片"
mkdir -p "$data/Holiday" "$data/Backup copy" "$data/Docs"
for i in 1 2 3; do
    head -c $((20000 + i * 1000)) /dev/urandom > "$data/Holiday/file $i.bin"
    cp "$data/Holiday/file $i.bin" "$data/Backup copy/file $i (1).bin"
done
cp "$data/Holiday/file 1.bin" "$data/Docs/file 1 again.bin"
echo "only once" > "$data/Docs/notes.txt"

case "$artifact" in
    *.dmg)
        mnt="$(mktemp -d)"
        hdiutil attach -nobrowse -readonly -mountpoint "$mnt" "$artifact" >/dev/null
        trap 'hdiutil detach "$mnt" >/dev/null || true' EXIT
        ls "$mnt"
        test -L "$mnt/Applications" && echo "dmg has the Applications shortcut"
        app="$(mktemp -d)/Dupster.app"
        ditto "$mnt/Dupster.app" "$app"   # like dragging it to Applications
        exe="$app/Contents/MacOS/Dupster"
        codesign --verify --deep "$app" && echo "Signature (ad-hoc) is valid"
        test -f "$app/Contents/Resources/dupster.icns" && echo "App icon present"
        /usr/libexec/PlistBuddy -c "Print :CFBundleIdentifier" "$app/Contents/Info.plist"
        ;;
    *.AppImage)
        chmod +x "$artifact"
        exe="$artifact"
        # CI machines and containers have no FUSE; users with FUSE run the file directly.
        export APPIMAGE_EXTRACT_AND_RUN=1
        ;;
    *) exe="$artifact" ;;
esac

run "$exe" --version
grep -q "Dupster [0-9]" <<<"$LAST_OUTPUT"
run "$exe" --check-update-connection
grep -q "Update endpoint TLS check passed" <<<"$LAST_OUTPUT"
run "$exe" --self-test
grep -q "self-test passed" <<<"$LAST_OUTPUT"

# A real scan through the window, the way the Finder/Explorer entry opens it.
DUPSTER_SELF_TEST_EXPECT_GROUPS=3 DUPSTER_SELF_TEST_SCREENSHOT="$SHOTS/$tag-$QT_QPA_PLATFORM.png" \
    run "$exe" gui "$data" --self-test
grep -q "found 3 groups" <<<"$LAST_OUTPUT"

# On Linux also open a real X11 window (xcb), the platform most desktops use.
if [[ "$artifact" == *.AppImage ]] && command -v xvfb-run >/dev/null; then
    QT_QPA_PLATFORM=xcb DUPSTER_SELF_TEST_EXPECT_GROUPS=3 \
        DUPSTER_SELF_TEST_SCREENSHOT="$SHOTS/$tag-xcb.png" \
        run xvfb-run -a -s "-screen 0 1440x900x24" "$exe" gui "$data" --self-test
    grep -q "self-test passed (xcb)" <<<"$LAST_OUTPUT"
fi

if [ -n "$cli" ]; then
    chmod +x "$cli"
    run "$cli" --version
    run "$cli" "$data" --export-json "$SHOTS/$tag-scan.json"
    grep -Eq '"duplicate_group_count": *3' "$SHOTS/$tag-scan.json" \
        || { cat "$SHOTS/$tag-scan.json"; echo "terminal app did not find the 3 groups"; exit 1; }
    echo "Terminal app found the 3 groups"
fi
echo "Smoke test passed for $(basename "$artifact")"
