#!/bin/sh
# Wrap dist/Decide.app into dist/Decide-<version>-macos-<arch>.dmg.
#
#   packaging/macos/build-dmg.sh <version>
set -eu

VERSION=$1
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
STAGING="$ROOT/build/dmg"

rm -rf "$STAGING"
mkdir -p "$STAGING"
cp -R "$ROOT/dist/Decide.app" "$STAGING/Decide.app"
# Lets the user drag the app onto the Applications folder.
ln -s /Applications "$STAGING/Applications"

hdiutil create -volname "Decide" -srcfolder "$STAGING" -ov -format UDZO \
    "$ROOT/dist/Decide-$VERSION-macos-$(uname -m).dmg"
