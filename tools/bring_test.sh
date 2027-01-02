#!/usr/bin/env bash
# bring_test.sh - what lies in `models` and `sounds` of a project, as others hand it out, is made into what a game reads.
# Blender is played by a script here, which says what it was asked and copies the file.
#
#   bash tools/bring_test.sh
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORBIT="$ROOT/dist/orbit.exe"
[ -x "$ORBIT" ] || { echo "build orbit first: bash tools/build_orbit.sh"; exit 1; }
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
fail() { echo "bring_test: FAIL - $1"; cat "$WORK/said.txt" 2> /dev/null; exit 1; }
cd "$WORK"
mkdir -p models/deep sounds
echo 'name = "bring"' > Orbit.toml
cat > bring.or <<'END'
use models
define main():
    loop f in ["cube", "deep/side"]:
        g = model_in(read_file("models/{f}.glb") or "")
        print_line("{f} {length(g.parts)} {length(g.parts[0].mesh.faces)} {g.parts[0].mesh.corners[2].at.y}")
END
bring() { ORION_BLENDER="${1:-none}" "$ORBIT" run > said.txt 2>&1; }

printf 'mtllib cube.mtl\nv 0 0 0\nv 1 0 0\nv 1 2 0\nv 0 2 0\nusemtl red\nf 1 2 3 4\n' > models/cube.obj
printf 'newmtl red\nKd 1 0 0\n' > models/cube.mtl
# One side: three corners of three real numbers, 0 0 0, 1 0 0 and 0 3 0, in a file whose name has a space in it.
printf '\0\0\0\0\0\0\0\0\0\0\0\0\0\0\200\77\0\0\0\0\0\0\0\0\0\0\0\0\0\0\100\100\0\0\0\0' > "models/deep/side 1.bin"
cat > models/deep/side.gltf <<'END'
{"asset":{"version":"2.0"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0}],"meshes":[{"primitives":[{"attributes":{"POSITION":0}}]}],
"accessors":[{"bufferView":0,"componentType":5126,"count":3,"type":"VEC3","min":[0,0,0],"max":[1,3,0]}],
"bufferViews":[{"buffer":0,"byteLength":36}],"buffers":[{"uri":"side%201.bin","byteLength":36}]}
END
bring
grep -q "cube 1 2 2" said.txt || fail "an .obj is not taken in"
grep -q "deep/side 1 1 3" said.txt || fail "a .gltf is not taken in"
bring; grep -q "is models/" said.txt && fail "what was made is made again"

# What it was made of is changed, also what lies beside it. What somebody saved there is let be.
sed 's/1 2 0/1 5 0/' models/cube.obj > new && mv new models/cube.obj
bring; grep -q "cube 1 2 5" said.txt || fail "an .obj that is saved anew is not taken in anew"
cp models/deep/side.glb models/cube.glb; echo "# more" >> models/cube.obj
bring; grep -q "cube 1 1 3" said.txt || fail "a .glb of one's own was written over"

# The rest is for Blender.
echo fox > models/fox.fbx; echo tune > "sounds/my tune.mp3"
bring; grep -q "fox.fbx is not taken in: that takes Blender\|fox.fbx is not taken in: Blender says" said.txt || fail "nobody is told that it takes Blender"
if case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) false ;; *) true ;; esac; then
    printf '#!/bin/sh\nfor a; do from="$to"; to="$a"; done\ncp "$from" "$to"\n' > blender.sh; chmod +x blender.sh
    touch models/fox.fbx sounds/*.mp3
    bring "$WORK/blender.sh"
    [ "$(cat models/fox.glb)" = fox ] && [ "$(cat "sounds/my tune.ogg")" = tune ] || fail "Blender was not asked"
fi
echo "  bring: .gltf, .obj, .fbx and .mp3 are taken in, and what is one's own is let be"
