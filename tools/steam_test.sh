#!/usr/bin/env bash
# Two players find each other and play through a Steam that is tests/steam/stand_in.c, one alone
# earns, scores and keeps a file, and without Steam the same program runs all the same.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORBIT="$ROOT/dist/orbit.exe"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp "$ROOT/tests/steam/play.or" "$work"
cd "$work" || exit 1
fail=0
wrong() { echo "  FAIL  $1"; fail=1; }
has() { tr -d '\r' < "$1" | grep -qxF -- "$2" || { wrong "$1 lacks: $2"; cut -c1-300 "$1"; }; }
"$ORBIT" build play.or > build.txt 2>&1 || { cat build.txt; echo "  FAIL  it does not build"; exit 1; }
exe=./play; [ -f "$exe" ] || exe=./play.exe
unset ORION_STEAM SteamAppId SteamGameId STAND_IN

case "$(uname -s)" in
    Linux) lib=libsteam_api.so; how="-fPIC" ;;
    Darwin) lib=libsteam_api.dylib; how="-fPIC" ;;
    *) lib=steam_api64.dll; how="" ;;
esac
"$exe" alone > none.txt 2>&1 || wrong "it stops without the library"
has none.txt "steam $lib is not beside the program|"
mkdir sdk
"${CLANG:-clang}" -shared $how -O1 "$ROOT/tests/steam/stand_in.c" -o "sdk/$lib" || { echo "  FAIL  the stand-in does not build"; exit 1; }
export ORION_STEAM="$work/sdk" STAND_IN_STATE=state
"$exe" alone > off.txt 2>&1 || wrong "it stops without Steam"
has off.txt "steam Steam is not running|"

STAND_IN=1 "$exe" alone +connect_lobby 109775240917155723 > one.txt 2>&1 || wrong "one alone stopped"
has one.txt "steam |Åsa"
has one.txt "news asked_in(109775240917155723, 0)"
has one.txt "stored boat 1 boats 3"
has one.txt "board Fastest 1 1"
has one.txt "rows 1 -2 1"
has one.txt 'news ranked("Fastest", 2, true)'
has one.txt 'news board_read("Fastest", [SteamRow{rank: 1, id: 76561197960287932, name: "Bo", score: 40}, SteamRow{rank: 2, id: 76561197960287931, name: "Åsa", score: 57}])'
has one.txt "earned true false 3"
has one.txt "kept true true true"
has one.txt "dropped true true"
has one.txt 'news no_way_in("the room is gone")'
has one.txt "shut down"

rm -f state
STAND_IN=1 "$exe" host > host.txt 2>&1 & host=$!
for _i in $(seq 50); do grep -q went_in host.txt && break; sleep 0.1; done
STAND_IN=2 "$exe" guest > guest.txt 2>&1 || wrong "the guest stopped"
wait "$host" || wrong "the host stopped"
has host.txt 'friend SteamFriend{id: 76561197960287932, name: "Bo", is_here: true, plays: true, room: 0}'
has host.txt "news somebody_came(76561197960287932)"
has host.txt "news somebody_left(76561197960287932)"
has guest.txt "map bay"
grep -q "news asked_in(.*, 76561197960287931)" guest.txt || wrong "the invitation did not come"
grep -q "news rooms_found(\[SteamRoom{.*owner: 76561197960287931, most: 2" guest.txt || wrong "the room was not found"
has host.txt "game |seat 0, 2 play, strayed 0"
has guest.txt "game |seat 1, 2 play, strayed 0"
# A stranger wrote to both all the while, and neither let them in.
! grep -q "let in 99" host.txt guest.txt || wrong "a stranger was let in"
both=0
for k in $(grep '^marks' guest.txt | grep -o '[0-9]*:[0-9]*'); do
    if grep '^marks' host.txt | grep -qw -- "$k"; then both=$((both + 1)); fi
done
[ $both -ge 1 ] || wrong "they were not in the same world: $(grep marks host.txt guest.txt)"

# One shares a castle, changes it, and another gets it.
rm -f state
export HOME="$work" XDG_DATA_HOME="$work/data" APPDATA="$work/data"
STAND_IN=1 "$exe" maker > maker.txt 2>&1 || wrong "the maker stopped"
has maker.txt "refused it has no title"
has maker.txt "on its way||something is being shared already"
has maker.txt "sent The keep [Castle;Small;] seen 0: first"
has maker.txt "again||true"
has maker.txt "sent The keep [Castle;Small;] seen -1: a gate"
has maker.txt "page steam://url/SteamWorkshopPage/480"
has maker.txt 'news not_shared(5, "it is not there any more")'
item=$(tr -d '\r' < maker.txt | sed -n 's/^number //p')
[ "$(grep -c "^news shared($item, " maker.txt)" = 2 ] || wrong "the second time it was not the same that was changed"
has maker.txt "page steam://url/CommunityFilePage/$item"
STAND_IN=2 "$exe" taker "$item" > taker.txt 2>&1 || wrong "the taker stopped"
has taker.txt "mods [\"$item\"]"
has taker.txt "got The keep|true|three"
has taker.txt "mods []"
[ "$(grep -c '^news' taker.txt)" = 2 ] || wrong "news of another game came through"

# In a page it builds, and says that there is none.
cat > page.or <<'OR'
use steam
public define why() -> text:
    edit s = open_steam(480)
    _ = steam_news(edit s)
    s.why
OR
if "$ORBIT" web page.or > web.txt 2>&1; then :
elif grep -q "wasm32" web.txt; then echo "  page: SKIP nothing here builds for the web"
else cat web.txt; wrong "it does not build for a page"; fi
if [ "$(uname -s)" = Linux ]; then
    "$ORBIT" package play.or linux > package.txt 2>&1 || { cat package.txt; wrong "it cannot be packaged"; }
    [ -f dist/play/$lib ] || wrong "the library is not beside the packaged game"
fi
[ $fail = 0 ] && echo "steam: two players met in a room and played, and one got the castle of the other, against a stand-in"
exit $fail
