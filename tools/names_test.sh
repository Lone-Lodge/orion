#!/usr/bin/env bash
# `orbit build --nsight`: a tool that looks on at the graphics card, NVIDIA's Nsight Graphics for one, is told what
# everything is called, and a shader holds the lines of Orion it is made of. A program built without it has nothing of
# it and answers the same.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
work="$ROOT/dist/.names_test"
rm -rf "$work"; mkdir -p "$work"; cd "$work" || exit 1
fail=0
wrong() { echo "  names: FAIL $1"; fail=1; }
cat > drops.or <<'OR'
use gpu
use math
use shader

type Drop: at: Vec2, size: f32
type Spot: at: Vec4, uv: Vec2

define fall(i: number, edit drops: list of Drop):
    # Down, and the next one a little more.
    drops[i] = Drop{..drops[i], at: vec2(drops[i].at.x, drops[i].at.y - 0.25)}

define place(corner: number, item: number, drops: list of Drop) -> Spot:
    d = drops[item]
    c = square_corner(corner)
    Spot{at: vec4(d.at.x + c.x * d.size, d.at.y + c.y * d.size, 0, 1), uv: c}

define wet(s: Spot) -> Vec4:
    if s.uv.x > 0: return vec4(0, 0, 1, 1)
    vec4(0, 1, 0, 1)

define main():
    choose shader_inputs([read_shader(shader_of(wet))]):
        ok(inputs) then print_line("{length(shader_spirv(read_shader(shader_of(wet)), inputs))} words")
        error(why) then print_line(why)
    choose card_start(8, 8):
        error(why) then print_line("SKIP {why}")
        ok(_name) then:
            drops = keep_data([Drop{at: vec2(0, 0.25), size: 1}])
            sheet = picture(8, 8, [])
            compute(work(shader_of(fall)), [drops])
            draw_on(sheet)
            background(vec4(0, 0, 0, 1))
            draw(look(shader_of(place), shader_of(wet)), 6, 1, [drops])
            seen = read_pixels(sheet)
            print_line("drawn {seen[0]} {seen[7]}")
            card_stop()
OR
exe=drops; case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) exe=drops.exe ;; esac
"$ROOT/dist/orbit.exe" build drops.or > /dev/null && mv "$exe" plain.exe || { echo "  names: FAIL it does not build"; exit 1; }
"$ROOT/dist/orbit.exe" build drops.or --nsight > /dev/null || { echo "  names: FAIL it does not build with --nsight"; exit 1; }
ORION_GPU_NAMES=1 ./plain.exe > plain.txt 2>&1 || { cat plain.txt; wrong "it ends badly"; }
ORION_GPU_NAMES=1 ORION_GPU_CHECK=1 "./$exe" > named.txt 2>&1 || { cat named.txt; wrong "it ends badly with --nsight"; }
grep -aq "said     if s.uv.x > 0" "$exe" || wrong "a shader does not hold what it is written as"
if grep -aq "said     if s.uv.x > 0" plain.exe; then wrong "a program without --nsight holds its own code"; fi
[ "$(head -1 plain.txt | cut -d' ' -f1)" -lt "$(head -1 named.txt | cut -d' ' -f1)" ] || wrong "the card is not told the lines"
if grep -q SKIP plain.txt; then sed 's/^/  names: /' plain.txt; [ "$fail" = 0 ]; exit; fi
if grep -q "named:\|begins:" plain.txt; then wrong "a program without --nsight tells its names"; fi
if grep -q Validation named.txt; then grep Validation named.txt | head -3; wrong "the driver is told something wrong"; fi
# Nsight is for NVIDIA's cards, so a Mac's Metal is told no names.
if [ "$(uname -s)" = Darwin ]; then [ "$fail" = 0 ] && echo "  names: ok, the shader has its lines"; exit "$fail"; fi
for said in "named: fall" "named: drops in fall" "begins: fall" "begins: on a picture 8x8" "begins: wet" "$(grep drawn plain.txt)"; do
    grep -qF "$said" named.txt || wrong "nothing says \"$said\""
done
[ "$fail" = 0 ] && echo "  names: ok, everything the card is given has its name" || { cat named.txt; exit 1; }
