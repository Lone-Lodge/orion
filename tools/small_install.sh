#!/usr/bin/env bash
# small_install.sh <packages> <folder> - an Orion without its orbs: the compiler, orbit, the runtime, the launcher and the
# templates, and the outlines of the orbs that <packages> holds (tools/orb_packages.sh). What a program needs is fetched.
set -eu
cd "$(dirname "$0")/.."
packages="$1" to="$2"
mkdir -p "$to/dist" "$to/vendor" "$to/tools" "$to/orbs" "$to/kits" "$to/packs"
for exe in orbit orion orion-lsp; do [ ! -f "dist/$exe.exe" ] || cp "dist/$exe.exe" "$to/dist/"; done
cp -r runtime templates "$to/"
cp -r "$packages/outlines" "$to/outlines"
cp vendor/vulkan_min.h "$to/vendor/"       # all that the runtime includes of it
cp -r tools/launcher "$to/tools/launcher"
# What `orbit package` makes an installer of a game with.
cp tools/setup_stub.or tools/setup_ui.html "$to/tools/"
cp CHANGELOG.md LICENSE NOTICE "$to/"
# The few orbs that every program is made with, so that a first one needs no net.
dist/orion.exe templates/windowless/start.or orbs orbs | tr -d '\r' | sed -n 's/^ORB //p' | while read -r orb; do cp -r "orbs/$orb" "$to/orbs/"; done
# Which Orion it is, for `orbit version` and the projects that are made with it.
sed -n 's|.*/v||p' "$to/outlines/from" > "$to/version"
