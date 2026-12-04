#!/bin/sh
# Wrap the PyInstaller bundle in dist/decide into dist/Decide-<version>-x86_64.AppImage.
#
#   packaging/linux/build-appimage.sh <version>
#
# Needs `appimagetool` on the PATH, or its location in $APPIMAGETOOL.
set -eu

VERSION=$1
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
APPDIR="$ROOT/build/Decide.AppDir"

rm -rf "$APPDIR"
mkdir -p "$APPDIR/usr/lib"
cp -r "$ROOT/dist/decide" "$APPDIR/usr/lib/decide"
cp "$ROOT/packaging/linux/decide.desktop" "$APPDIR/decide.desktop"
cp "$ROOT/packaging/icons/decide.png" "$APPDIR/decide.png"
install -m 755 "$ROOT/packaging/linux/AppRun" "$APPDIR/AppRun"

ARCH=x86_64 "${APPIMAGETOOL:-appimagetool}" "$APPDIR" "$ROOT/dist/Decide-$VERSION-x86_64.AppImage"
