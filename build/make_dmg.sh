#!/usr/bin/env bash
#
# Wrap dist/PDF2MD.app into a drag-to-Applications .dmg.
#
# Prereq: run the PyInstaller build first so dist/PDF2MD.app exists:
#   pyinstaller build/pyinstaller.spec --distpath dist --workpath build/work --noconfirm
#
# Uses only macOS-native hdiutil (no extra dependencies). Produces
# dist/PDF2MD.dmg. Not code-signed: first launch needs right-click -> Open.
set -euo pipefail

# Resolve repo root from this script's location so it works from anywhere.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APP="$ROOT/dist/PDF2MD.app"
DMG="$ROOT/dist/PDF2MD.dmg"
STAGING="$ROOT/build/dmg-staging"
VOL_NAME="PDF2MD"

if [[ ! -d "$APP" ]]; then
  echo "error: $APP not found — run the PyInstaller build first." >&2
  exit 1
fi

# Fresh staging folder holding the app + a symlink to /Applications, so the
# mounted DMG shows the familiar "drag PDF2MD onto Applications" layout.
rm -rf "$STAGING" "$DMG"
mkdir -p "$STAGING"
cp -R "$APP" "$STAGING/"
ln -s /Applications "$STAGING/Applications"

hdiutil create \
  -volname "$VOL_NAME" \
  -srcfolder "$STAGING" \
  -ov \
  -format UDZO \
  "$DMG"

rm -rf "$STAGING"
echo "Built $DMG"
