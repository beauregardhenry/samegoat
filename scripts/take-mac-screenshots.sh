#!/bin/zsh
set -euo pipefail

# Takes the Mac App Store screenshots from the demo family at 2880 x 1800, the largest size App
# Store Connect accepts. Like take-screenshots.sh, each shot is staged with launch arguments that
# only Local builds read (see Shared/Views/ScreenshotSetup.swift). Needs a Retina screen, and the
# first run asks for Screen Recording permission for the terminal.
#
#   ./scripts/take-mac-screenshots.sh        writes PNGs to docs/app-store/screenshots/mac/

PROJECT_ROOT="${0:A:h:h}"
OUT="$PROJECT_ROOT/docs/app-store/screenshots/mac"
APP="$PROJECT_ROOT/build/mac-shots/Build/Products/Local/SameGoat.app"

# name  member  section
SHOTS=(
    "1-kid-chores Ava chores"
    "2-kid-rewards Ava rewards"
    "3-family-board Mama board"
    "4-parent-chores Mama chores"
    "5-parent-review Mama review"
)

cd "$PROJECT_ROOT"
[[ -d SameGoat.xcodeproj ]] || xcodegen generate

print "Building the Local Mac app."
# Local builds are signed ad hoc with no entitlements, so they run without a provisioning profile.
xcodebuild -project SameGoat.xcodeproj -scheme SameGoat-macOS-Local -configuration Local \
    -destination 'platform=macOS' -derivedDataPath build/mac-shots \
    CODE_SIGN_ENTITLEMENTS= CODE_SIGN_STYLE=Manual CODE_SIGN_IDENTITY=- build -quiet

# Prints the window number of the running Local app's main window.
window_id() {
    swift - <<'EOF'
import CoreGraphics
let list = CGWindowListCopyWindowInfo([.optionOnScreenOnly], kCGNullWindowID) as? [[String: Any]] ?? []
let match = list.first {
    ($0[kCGWindowOwnerName as String] as? String ?? "").contains("Goat") && ($0[kCGWindowLayer as String] as? Int) == 0
}
print(match?[kCGWindowNumber as String] as? Int ?? 0)
EOF
}

quit_app() { pkill -f "$APP/Contents/MacOS/SameGoat" 2>/dev/null || true; sleep 1; }

mkdir -p "$OUT"
for shot in "${SHOTS[@]}"; do
    name="${shot%% *}" rest="${shot#* }"
    member="${rest%% *}" section="${rest#* }"
    quit_app
    open -n "$APP" --args -screenshotMember "$member" -screenshotSection "$section" -screenshotWindow 1440x900
    sleep 6
    id=$(window_id)
    [[ "$id" != 0 ]] || { print "No Same Goat window found."; exit 1; }
    # -o leaves out the window shadow; the rounded corners stay transparent, so flatten onto white.
    screencapture -x -o -l "$id" "$OUT/$name.png"
    sips -s format jpeg "$OUT/$name.png" --out "$OUT/$name.jpg" >/dev/null
    sips -s format png "$OUT/$name.jpg" --out "$OUT/$name.png" >/dev/null
    rm "$OUT/$name.jpg"
    print "  mac/$name.png"
done
quit_app
print "Done. Upload $OUT to App Store Connect."
