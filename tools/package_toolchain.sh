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
# own installer. What ships: dist/{orbit,orion,orion-lsp}.exe, runtime/, the launcher, the templates, the documentation
# and an outline of each orb (tools/small_install.sh). The orbs themselves are fetched as programs need them, so what is
# in dist/packages/<version> has to lie in the release v<version> on GitHub before anybody installs this.
# clang is NOT bundled - the first build without it says what to install.
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VERSION="${1:-$(date +%Y.%m.%d)}"
STAGE="$ROOT/dist/.toolchain/orion"

rm -rf "$ROOT/dist/.toolchain"
bash "$ROOT/tools/orb_packages.sh" "$VERSION"
bash "$ROOT/tools/small_install.sh" "$ROOT/dist/packages/$VERSION" "$STAGE"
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
