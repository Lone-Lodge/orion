#!/usr/bin/env bash
# A game that is changed while it runs is told when the change breaks a goal it guards, and
# when the next one mends it: what the guard knew has to come along to the new code.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
work=$(mktemp -d)
cd "$work" || exit 1
cat > ball.or << 'END'
use live_link
type Parts: at: maybe f32
type Ball: y: f32, up: f32
type Game: guard: Guard<Ball>

pull = 1.0

define fall(b: Ball, _move: number) -> Ball:
    up = b.up - pull * 0.01
    Ball{y: b.y + up, up: up}

define flight() -> Trial<Ball>:
    trial((seed: number) -> Ball: Ball{y: 10, up: 0.1 + seed * 0.001}, fall, 1, 40, [always("the ball stays up", (b: Ball) -> truth: b.y > 0)])

define main():
    edit g = Game{guard: new_guard(30)}
    edit live: Bridge<Game, Parts> = open_bridge("", PORT)
    loop:
        if meet(edit live, edit g, (was: Game, _scene: Scene<Parts>) -> Game: was, (_g: Game, _path: text) -> maybe Parts: none):
            loop n in keep_watch(edit g.guard, flight(), "", 10):
                print_line(news_in_words(n))
                # The last that is waited for below; the game ends by itself.
                if news_in_words(n) is "the ball stays up: holds again": return
END
sed -i.old "s/PORT/$((20000 + $$ % 20000))/" ball.or
"$ROOT/dist/orbit.exe" run ball.or > out.txt 2>&1 & game=$!
trap 'kill "$game" 2>/dev/null; rm -rf "$work"' EXIT
# For at most forty seconds: a slow machine builds twice in that time.
said() { local _i; for _i in $(seq 400); do grep -q "$1" out.txt && return 0; sleep 0.1; done; echo "  FAIL  never told: $1"; cat out.txt; exit 1; }
said "stays up: holds$"
sed -i.old 's/^pull = 1.0/pull = 3.0/' ball.or
said "stays up: no longer holds, in world "
sed -i.old 's/^pull = 3.0/pull = 0.5/' ball.or
said "stays up: holds again"
wait "$game" || { echo "  FAIL  it did not end well"; exit 1; }
echo "  guard: green"
