#!/usr/bin/env bash
# Package the orion toolchain itself as a real installer:
#
#   dist/orion-<version>-win.zip        the toolchain, portable
#   dist/orion-<version>-setup.exe      double-click install: per-user,
#                                       own uninstall, and <install>\dist
#                                       joins the user PATH so `orbit`
#                                       works in every new terminal
#
# Same stub every `orbit package` app ships with - the toolchain eats its
# own installer. What ships: dist/{orbit,orion,orion-lsp}.exe, runtime/
# (the C every build links against) with vendor/, orbs/ (the stdlib), the launcher, and the documentation. clang is NOT
# bundled - the first build without it says what to install.
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VERSION="${1:-$(date +%Y.%m.%d)}"
STAGE="$ROOT/dist/.toolchain/orion"

rm -rf "$ROOT/dist/.toolchain"
mkdir -p "$STAGE/dist"
cp "$ROOT/dist/orbit.exe" "$ROOT/dist/orion.exe" "$STAGE/dist/"
[ -f "$ROOT/dist/orion-lsp.exe" ] && cp "$ROOT/dist/orion-lsp.exe" "$STAGE/dist/"
cp -r "$ROOT/orbs" "$STAGE/orbs"
[ -d "$ROOT/kits" ] && cp -r "$ROOT/kits" "$STAGE/kits"
cp -r "$ROOT/runtime" "$STAGE/runtime"
cp -r "$ROOT/vendor" "$STAGE/vendor"       # headers the runtime includes: no window without them
# `orbit launch`: its source, built at the first start, with the templates and news it shows.
mkdir -p "$STAGE/tools"
cp -r "$ROOT/tools/launcher" "$STAGE/tools/launcher"
cp -r "$ROOT/templates" "$STAGE/templates"
cp "$ROOT/CHANGELOG.md" "$STAGE/CHANGELOG.md"
# What `orbit package` makes an installer of a game with.
cp "$ROOT/tools/setup_stub.or" "$ROOT/tools/setup_ui.html" "$STAGE/tools/"
# What `orbit learn` shows. The one who installs it has no need of what it is made with.
bash "$ROOT/tools/learn.sh" page
mkdir -p "$STAGE/dist/learn"
cp -r "$ROOT/dist/learn/site" "$STAGE/dist/learn/site"

ZIP="$ROOT/dist/orion-$VERSION-win.zip"
rm -f "$ZIP"
(cd "$ROOT/dist/.toolchain" && "C:/Windows/System32/tar.exe" -a -c -f "$ZIP" orion)
rm -rf "$ROOT/dist/.toolchain"

cd "$ROOT"
./dist/orbit.exe setup orion "$VERSION" "dist/orion-$VERSION-win.zip" dist "dist/orbit.exe"
