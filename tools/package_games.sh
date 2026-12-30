#!/usr/bin/env bash
# package_games.sh linux windows - packs every game in games/, and the Showcase, into dist/games.
set -eu
cd "$(dirname "$0")/.."
ROOT="$PWD"
rm -rf dist/games && mkdir -p dist/games
for game in games/*/ examples/showcase/; do
    name="$(basename "$game")"
    echo "== $name"
    (cd "$game" && "$ROOT/dist/orbit.exe" package "$name.or" "$@")
    mkdir "dist/games/$name"
    # What they were made in lies beside the packages; a page is a folder.
    cp -R "$game"dist/*-* "dist/games/$name/"
done
