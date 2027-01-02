#!/usr/bin/env bash
# lsp_test.sh - drive the language server over a pipe and check its answers.
#
# The old extension shipped `lsp-smoke.test.js`, a node test against a binary
# nobody could rebuild. This talks to dist/orion-lsp.exe the way an editor does:
# real Content-Length framing on stdin, responses read back off stdout.
#
#   bash tools/lsp_test.sh
#
# Exit code is the number of failed checks.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
# The compiler recurses deep; Windows reserves stack in the exe (/STACK),
# POSIX raises it here - without this, arm64 macOS segfaulted SILENTLY on
# the deepest compiles (closure combos) while linux squeaked by on 8 MB.
case "$(uname -s 2>/dev/null || echo Windows)" in
    MINGW*|MSYS*|CYGWIN*|Windows*) : ;;
    *) ulimit -s unlimited 2>/dev/null || ulimit -s 65500 2>/dev/null || true ;;
esac
LSP="$ROOT/dist/orion-lsp.exe"
# The server SPAWNS the compiler, so the path it gets has to be one a native
# process understands: MSYS's `/c/Users/...` is not.
ORION="$(cygpath -m "$ROOT/dist/orion.exe" 2>/dev/null || echo "$ROOT/dist/orion.exe")"
WORBS="$(cygpath -m "$ROOT/orbs" 2>/dev/null || echo "$ROOT/orbs")"
[ -x "$LSP" ] || { echo "no dist/orion-lsp.exe - bash tools/build_lsp.sh"; exit 1; }

TMP="$ROOT/dist/.lsp-test"
rm -rf "$TMP"; mkdir -p "$TMP"
DOC="$TMP/sample.or"
# A file with ONE deliberate error on line 6: `oops` is not defined.
cat > "$DOC" <<'ORION'
type Point: x: number, y: number

define area(p: Point) -> number:
    p.x * p.y

define broken() -> number:
    oops

define main() -> number:
    area(Point{x: 2, y: 3})
ORION
# The URI must carry the path the OS understands, not the shell's view of it: an
# MSYS `/c/Users/...` means nothing to a native binary. `cygpath -m` gives
# `C:/Users/...`, and the drive colon is then percent-encoded the way a real
# editor sends it - which is exactly the case uri_to_path has to handle.
WDOC="$(cygpath -m "$DOC" 2>/dev/null || echo "$DOC")"
case "$WDOC" in
    ?:/*) URI="file:///$(printf '%s' "$WDOC" | sed 's|^\(.\):|\1%3A|')" ;;
    /*)   URI="file://$WDOC" ;;
    *)    URI="file:///$WDOC" ;;
esac
DOC_TEXT="$(sed 's/\\/\\\\/g; s/"/\\"/g' "$DOC" | awk '{printf "%s\\n", $0}')"

msg() {  # $1 = json body
    local LC_ALL=C  # bytes, not characters
    printf 'Content-Length: %s\r\n\r\n%s' "${#1}" "$1"
}

# Two files that use each other's names, for "find uses" and "rename".
mkdir -p "$TMP/folder/orbs/shapes" "$TMP/folder/dist"
USES="$TMP/folder/orbs/shapes/lib.or"
cat > "$USES" <<'ORION'
type box: size: number, name: text
type ring: size: number

define rim(r: ring) -> number:
    r.size * 6

public define area(of_box: number, by = 1) -> number:
    of_box * by

define shown(b: box) -> text:
    a = area(b.size, by: 2)
    "😀 {a} {b.size} {area(of_box: a)} a"

define main():
    print_line("{shown(box{size: 2, name: "a"})} {rim(ring{size: 1})}")

define both(b: box, r: ring) -> text:
    "{r.size} {b.size} {r.size}"
ORION
# Another program with a type of the same name: none of its fields are meant.
cat > "$TMP/folder/other.or" <<'ORION'
type box: size: number

define main() -> number:
    b = box{size: 3}
    b.size
ORION
cat > "$TMP/folder/user.or" <<'ORION'
define main() -> number:
    area(3, by: 2) + area(of_box: 1)
ORION
# Two orbs with a type of the same name, and a file that uses both.
mkdir -p "$TMP/folder/orbs/nets" "$TMP/folder/orbs/sails"
printf 'public type sheet: knots: number\n' > "$TMP/folder/orbs/nets/lib.or"
printf 'public type sheet: seams: number\n' > "$TMP/folder/orbs/sails/lib.or"
cat > "$TMP/folder/both.or" <<'ORION'
use nets
use sails
define of_both(a: nets.sheet, _b: list of sails.sheet) -> number: a.knots
define made() -> nets.sheet: nets.sheet{knots: 2}
ORION
# What a build left behind is not the program.
cp "$TMP/folder/user.or" "$TMP/folder/dist/old.or"
folder_uri() { case "$1" in /*) echo "file://$1" ;; ?:/*) echo "file:///$(printf '%s' "$1" | sed 's|^\(.\):|\1%3A|')" ;; esac; }
WFOLDER="$(cygpath -m "$TMP/folder" 2>/dev/null || echo "$TMP/folder")"
FOLDER_URI="$(folder_uri "$WFOLDER")"
USES_URI="$FOLDER_URI/orbs/shapes/lib.or"
use_doc() { # file uri
    msg "{\"jsonrpc\":\"2.0\",\"method\":\"textDocument/didOpen\",\"params\":{\"textDocument\":{\"uri\":\"$2\",\"text\":\"$(sed 's/\\/\\\\/g; s/"/\\"/g' "$1" | awk '{printf "%s\\n", $0}')\"}}}"
}
at() { # id method line character more
    msg "{\"jsonrpc\":\"2.0\",\"id\":$1,\"method\":\"textDocument/$2\",\"params\":{\"textDocument\":{\"uri\":\"$USES_URI\"},\"position\":{\"line\":$3,\"character\":$4}${5:-}}}"
}

asks() { # id method line character: of the document that is written in
    msg "{\"jsonrpc\":\"2.0\",\"id\":$1,\"method\":\"textDocument/$2\",\"params\":{\"textDocument\":{\"uri\":\"$LIVE\"},\"position\":{\"line\":$3,\"character\":$4}}}"
}
LIVE="$FOLDER_URI/sk%c3%B6n.or"
cat > "$TMP/live" <<'ORION'
type Point: across: number, down: number

define main() -> number:
    b: Point = Point{across: 1, down: 2}
    b.down
    c = Point{across: 1, down: 2}
    area(c.down, by: 2)
    print_line("å {b.across}")
    0
ORION

REQ_FILE="$TMP/requests"
{
    msg "{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"initialize\",\"params\":{\"rootUri\":\"$FOLDER_URI\",\"initializationOptions\":{\"compiler\":\"$ORION\",\"orbs\":\"$WORBS\"}}}"
    msg "{\"jsonrpc\":\"2.0\",\"method\":\"textDocument/didOpen\",\"params\":{\"textDocument\":{\"uri\":\"$URI\",\"text\":\"$DOC_TEXT\"}}}"
    msg "{\"jsonrpc\":\"2.0\",\"id\":2,\"method\":\"textDocument/documentSymbol\",\"params\":{\"textDocument\":{\"uri\":\"$URI\"}}}"
    msg "{\"jsonrpc\":\"2.0\",\"id\":3,\"method\":\"textDocument/definition\",\"params\":{\"textDocument\":{\"uri\":\"$URI\"},\"position\":{\"line\":9,\"character\":5}}}"
    msg "{\"jsonrpc\":\"2.0\",\"id\":4,\"method\":\"textDocument/hover\",\"params\":{\"textDocument\":{\"uri\":\"$URI\"},\"position\":{\"line\":9,\"character\":5}}}"
    msg "{\"jsonrpc\":\"2.0\",\"id\":6,\"method\":\"textDocument/completion\",\"params\":{\"textDocument\":{\"uri\":\"$URI\"},\"position\":{\"line\":9,\"character\":4}}}"
    # Line 3 is `    p.x * p.y` - asking right after `p.` must give what belongs
    # to a Point (its fields, and the fns that take one first), not every name.
    msg "{\"jsonrpc\":\"2.0\",\"id\":7,\"method\":\"textDocument/completion\",\"params\":{\"textDocument\":{\"uri\":\"$URI\"},\"position\":{\"line\":3,\"character\":6}}}"
    # Formatting: a second doc with a tab, trailing spaces and a double blank
    # line - the format key must answer one whole-document edit that fixes all
    # three. The clean doc above must answer no edits.
    msg "{\"jsonrpc\":\"2.0\",\"method\":\"textDocument/didOpen\",\"params\":{\"textDocument\":{\"uri\":\"file:///fmt-sample.or\",\"text\":\"define main() -> number:\\n\\tx = 1  \\n\\n\\n    x\\n\"}}}"
    msg "{\"jsonrpc\":\"2.0\",\"id\":8,\"method\":\"textDocument/formatting\",\"params\":{\"textDocument\":{\"uri\":\"file:///fmt-sample.or\"}}}"
    msg "{\"jsonrpc\":\"2.0\",\"id\":9,\"method\":\"textDocument/formatting\",\"params\":{\"textDocument\":{\"uri\":\"$URI\"}}}"
    # An answer that holds more bytes than characters.
    msg "{\"jsonrpc\":\"2.0\",\"method\":\"textDocument/didOpen\",\"params\":{\"textDocument\":{\"uri\":\"file:///åäö.or\",\"text\":\"define main():\\n    print_line(\\\"räksmörgås 😀\\\")  \\n\"}}}"
    msg "{\"jsonrpc\":\"2.0\",\"id\":10,\"method\":\"textDocument/formatting\",\"params\":{\"textDocument\":{\"uri\":\"file:///åäö.or\"}}}"
    # Neither may stop the server: text that is not JSON, and an id that is a text.
    msg "{\"jsonrpc\":"
    msg "{\"jsonrpc\":\"2.0\",\"id\":\"ten\",\"method\":\"textDocument/formatting\",\"params\":{\"textDocument\":{\"uri\":\"$URI\"}}}"
    # Uses and new names, in two files of an open folder. `size` belongs to two
    # types, and only the compiler knows which one `b.size` is read from.
    use_doc "$USES" "$USES_URI"
    at 20 references 6 14 ',"context":{"includeDeclaration":true}'  # area
    at 21 references 6 14 ',"context":{"includeDeclaration":false}'
    at 22 rename 6 20 ',"newName":"side"'       # of_box, a parameter: its name in a call too
    at 23 rename 0 10 ',"newName":"wide"'       # size of box, not of ring
    at 24 rename 11 9 ',"newName":"left"'       # a name inside a text, after an emoji
    at 25 rename 6 14 ',"newName":"loop"'
    at 26 rename 11 9 ',"newName":"shown"'
    use_doc "$TMP/folder/orbs/nets/lib.or" "$FOLDER_URI/orbs/nets/lib.or"
    msg "{\"jsonrpc\":\"2.0\",\"id\":29,\"method\":\"textDocument/rename\",\"params\":{\"textDocument\":{\"uri\":\"$FOLDER_URI/orbs/nets/lib.or\"},\"position\":{\"line\":0,\"character\":14},\"newName\":\"web\"}}"
    at 27 prepareRename 14 6                    # print_line
    at 28 prepareRename 11 9
    msg "{\"jsonrpc\":\"2.0\",\"method\":\"textDocument/didOpen\",\"params\":{\"textDocument\":{\"uri\":\"$LIVE\",\"text\":\"define old() -> number: 1\"}}}"
    msg "{\"jsonrpc\":\"2.0\",\"method\":\"textDocument/didChange\",\"params\":{\"textDocument\":{\"uri\":\"$LIVE\"},\"contentChanges\":[{\"text\":\"$(sed 's/\\/\\\\/g; s/"/\\"/g' "$TMP/live" | awk '{printf "%s\\n", $0}')\"}]}}"
    # A document that is written in: the server goes by the last text, not by the file. Its address has
    # letters in hexadecimal, small and large, as editors write them.
    asks 40 definition 6 6                      # area, in an orb of the folder
    asks 41 hover 6 6
    asks 42 definition 7 6                      # print_line, which no file declares
    asks 48 definition 6 11                     # across, a field, asked at its use
    asks 49 definition 6 9                      # c, which the body gives a value
    asks 43 definition 60 2                     # past the end
    asks 44 hover 1 0                           # an empty line
    asks 45 completion 4 6                      # after `b.`, where `b: Point = ...` says what it is
    asks 46 completion 6 11                     # after `c.`, where `c = Point{` does
    asks 47 foldingRange 6 9                    # nothing here answers that
    asks 52 signatureHelp 6 17                  # inside `area(c.down, by: 2)`, at the second
    asks 53 signatureHelp 4 6                   # in no call
    mend() { # id line character end message
        msg "{\"jsonrpc\":\"2.0\",\"id\":$1,\"method\":\"textDocument/codeAction\",\"params\":{\"textDocument\":{\"uri\":\"$LIVE\"},\"context\":{\"diagnostics\":[{\"range\":{\"start\":{\"line\":$2,\"character\":$3},\"end\":{\"line\":$2,\"character\":$4}},\"message\":\"$5\"}]}}}"
    }
    mend 54 4 5 6 '`Point` has no field `down`; did you mean `across`?'
    mend 55 6 4 5 '`c` cannot change; write `edit c = ...` where it is born, or give the new value a name of its own'
    mend 56 5 4 5 'the name `c` is never read; use it, take it away, or call it `_c` when that is meant'
    msg "{\"jsonrpc\":\"2.0\",\"id\":57,\"method\":\"workspace/symbol\",\"params\":{\"query\":\"RIM\"}}"
    msg "{\"jsonrpc\":\"2.0\",\"method\":\"textDocument/didSave\",\"params\":{\"textDocument\":{\"uri\":\"$LIVE\"},\"text\":\"define kept() -> number: 1\"}}"
    msg "{\"jsonrpc\":\"2.0\",\"id\":50,\"method\":\"textDocument/documentSymbol\",\"params\":{\"textDocument\":{\"uri\":\"$LIVE\"}}}"
    msg "{\"jsonrpc\":\"2.0\",\"method\":\"textDocument/didClose\",\"params\":{\"textDocument\":{\"uri\":\"$LIVE\"}}}"
    asks 51 definition 0 8                      # kept, which was never on disk
} > "$REQ_FILE"
goodbye() {
    msg "{\"jsonrpc\":\"2.0\",\"id\":5,\"method\":\"shutdown\",\"params\":{}}"
    msg "{\"jsonrpc\":\"2.0\",\"method\":\"exit\",\"params\":{}}"
}
# What is wrong comes when the compiler has said it, and the server waits for nobody.
until_told() { # file words
    local n=0
    until grep -qaF "$2" "$1" 2>/dev/null; do n=$((n + 1)); [ "$n" -lt 900 ] || return 0; sleep 0.1; done
}

OUT="$TMP/out"
TO="$(command -v timeout || command -v gtimeout || true)"
# So long that only a server that hangs reaches it: a slow Windows runner takes up to 90 s.
{ cat "$REQ_FILE"; until_told "$OUT" '`oops` is not declared here'; goodbye; } | ${TO:+"$TO" 240} "$LSP" > "$OUT" 2>"$TMP/err" || true

# A project: `orbit check` is asked about the whole of it, with the open files as they are in the editor. On the disk
# nothing is wrong. A file that the program does not use is asked about by itself.
mkdir -p "$TMP/walk"
printf '[package]\nname = "walk"\nversion = "0.1.0"\n' > "$TMP/walk/Orbit.toml"
printf 'use steps\ndefine main():\n    print_line("{taken(3)}")\n' > "$TMP/walk/walk.or"
printf 'public define taken(n: number) -> number: n * 2\n' > "$TMP/walk/steps.or"
printf 'define alone() -> number: 1\n' > "$TMP/walk/aside.or"
STEPS="$FOLDER_URI/../walk/steps.or"; STEPS="${STEPS/folder\/..\//}"
OUT2="$TMP/out2"
open_as() { msg "{\"jsonrpc\":\"2.0\",\"method\":\"textDocument/didOpen\",\"params\":{\"textDocument\":{\"uri\":\"$1\",\"text\":\"$2\"}}}"; }
change_to() { msg "{\"jsonrpc\":\"2.0\",\"method\":\"textDocument/didChange\",\"params\":{\"textDocument\":{\"uri\":\"$STEPS\"},\"contentChanges\":[{\"text\":\"$1\"}]}}"; }
{
    msg "{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"initialize\",\"params\":{\"initializationOptions\":{\"compiler\":\"$ORION\",\"orbs\":\"$WORBS\"}}}"
    open_as "$STEPS" 'public define taken(n: number) -> number: n * nowhere\n'
    until_told "$OUT2" '`nowhere` is not declared'
    change_to '\n\npublic define taken(n: number) -> number: n * nobody\n'
    until_told "$OUT2" '`nobody` is not declared'
    change_to 'public define taken(n: number) -> number: (n * 2\n'
    until_told "$OUT2" 'is never closed'
    change_to 'public define taken(n: number) -> number: n * 2\n'
    until_told "$OUT2" '"diagnostics":[]'
    open_as "${STEPS/steps.or/aside.or}" 'define alone() -> number: nothing_here\n'
    until_told "$OUT2" '`nothing_here` is not declared'
    # Where nothing can be written beside it, as in a folder that is not there yet.
    open_as "file:///no_such_folder/new.or" 'define alone() -> number: not_there\n'
    until_told "$OUT2" '`not_there` is not declared'
    goodbye
} | ${TO:+"$TO" 240} "$LSP" > "$OUT2" 2>>"$TMP/err" || true
for f in "$TMP"/walk/build/*_check/*/; do echo over > "$f/alive"; done

pass=0; fail=0
check() {  # $1 = label, $2 = pattern
    if grep -qF "$2" "$OUT"; then
        printf "  %-34s ok\n" "$1"; pass=$((pass + 1))
    else
        printf "  %-34s FAILED (no match for: %s)\n" "$1" "$2"; fail=$((fail + 1))
    fi
}

check "initialize -> capabilities"      '"documentSymbolProvider":true'
check "server identifies itself"        '"name":"orion-lsp"'
check "diagnostics published"           '"method":"textDocument/publishDiagnostics"'
check "the real error is reported"      '`oops` is not declared here'
check "diagnostic is on line 6 (0-based 5)" '"line":5'
told() { # label words line: in the second talk
    if grep -aF "$2" "$OUT2" | grep -qF "\"line\":$3"; then printf "  %-34s ok\n" "$1"; pass=$((pass + 1))
    else printf "  %-34s FAILED (no %s on line %s)\n" "$1" "$2" "$3"; tail -c 1500 "$OUT2"; fail=$((fail + 1)); fi
}
told "a project's file as it is written" '`nowhere` is not declared here' 0
told "on the line where it is now"       '`nobody` is not declared here' 2
told "an open bracket"                   'is never closed' 0
told "a file nobody uses"                '`nothing_here` is not declared here' 0
told "a file in a folder not there yet"   '`not_there` is not declared here' 0
check "outline: the type"               '"name":"Point","kind":23'
check "outline: a function"             '"name":"area","kind":12'
check "go-to-definition answers"        '"id":3,"result":{"uri"'
check "hover shows the declaration"     'define area(p: Point) -> number:'
check "shutdown answered"               '"id":5,"result":null'
# Completion is declaration-based: names from this file, from the orbs, and the
# keywords. It does NOT claim to know which would type-check at the cursor.
check "completion: own declaration"     '"label":"area","kind":3,"detail":"this file"'
check "completion: a stdlib orb name"   '"detail":"orb core"'
check "completion: a keyword"           '"label":"loop","kind":14'
# Type-aware: after `p.` where p is a Point, the FIELDS of Point and the
# functions whose first parameter is a Point - `x.f()` is `f(x)`, so both are
# things you can actually write there.
check "after a dot: the type's field"   '"label":"x","kind":5,"detail":"field: number"'
check "after a dot: a fn taking it"     '"label":"area","kind":2,"detail":"Point.area() -> number"'
check "format key announced"            '"documentFormattingProvider":true'
check "formatting fixes the dirty doc"  '"newText":"define main() -> number:\n    x = 1\n\n    x\n"'
check "a text id comes back as one"     '"id":"ten","result":[]'
check "formatting no-ops the clean doc" '"id":9,"result":[]'

check "formatting keeps å, ä and ö"     'räksmörgås 😀'
# The places in one answer: `file line:character`, in order.
places() { # id
    grep -aoE "\"id\":$1,\"result\":.*" "$OUT" | head -1 | grep -aoE '[a-zA-Z0-9%]+\.or"|"start":\{"line":[0-9]+,"character":[0-9]+' \
        | sed -E 's/"start":\{"line":([0-9]+),"character":([0-9]+)/\1:\2/; s/\.or"//' | tr '\n' ' ' | sed 's/ $//'
}
same() { # label, what it is, what it should be
    if [ "$2" = "$3" ]; then printf "  %-34s ok\n" "$1"; pass=$((pass + 1))
    else printf "  %-34s FAILED\n      got  %s\n      want %s\n" "$1" "$2" "$3"; fail=$((fail + 1)); fi
}
same "uses in both files"         "$(places 20)" "lib 6:14 lib 10:8 lib 11:22 user 1:4 user 1:21"
same "uses without the declaration" "$(places 21)" "lib 10:8 lib 11:22 user 1:4 user 1:21"
same "rename a parameter"         "$(places 22)" "lib 6:19 7:4 11:27 user 1:26"
same "rename a field of one type" "$(places 23)" "lib 0:10 10:15 11:15 14:27 17:17"
same "rename one of two orbs' type" "$(places 29)" "lib 0:12 both 2:23 3:22 3:34"
same "rename inside a text"       "$(places 24)" "lib 10:4 11:9 11:35"
same "definition in an orb of the folder" "$(places 40)" "lib 6:14"
check "hover on it"                     'public define area(of_box: number, by = 1) -> number:'
check "nobody declared a built-in"      '"id":42,"result":null'
check "past the end there is nothing"   '"id":43,"result":null'
check "nor on an empty line"            '"id":44,"result":null'
check "after a name with its type"      '"id":45,"result":{"isIncomplete":false,"items":[{"label":"across"'
check "after a name made of a record"   '"id":46,"result":{"isIncomplete":false,"items":[{"label":"across"'
check "a call says what it takes"       '"id":52,"result":{"signatures":[{"label":"public define area(of_box: number, by = 1) -> number:"'
check "and which one is written"        '"parameters":[{"label":"of_box: number"},{"label":"by = 1"}]}],"activeSignature":0,"activeParameter":1}'
check "no call, nothing to say"         '"id":53,"result":null'
check "a misspelled field is mended"    '"title":"Write `across`"'
same "where it stands"                  "$(places 54)" "sk%c3%B6n 4:6"
same "a name is allowed to change"      "$(places 55)" "sk%c3%B6n 5:4"
check "a name nobody reads"             '"title":"Call it `_c`"'
check "a name in the whole folder"      '"id":57,"result":[{"name":"rim","kind":12'
check "a question it does not know"     '"id":47,"error":{"code":-32601'
check "what is saved comes with its text" '"id":50,"result":[{"name":"kept"'
check "a closed file is the one on disk" '"id":51,"result":null'
same "definition of a field"            "$(places 48 | sed 's/.* //')" "0:28"
same "definition of a name in a body"   "$(places 49 | sed 's/.* //')" "5:4"
check "a new name is one the language lacks" '"id":25,"error":{"code":-32803,"message":"`loop` is a word of the language"}'
check "or that means something already" '`shown` already stands for something at shapes/lib.or:10'
check "a built-in keeps its name"    '`print_line` is not declared in the files here'
check "the editor may ask for a name" '"id":28,"result":{"range":{"start":{"line":11,"character":9},"end":{"line":11,"character":10}},"placeholder":"a"}'
# Every length must land where the next message begins, as an editor reads it.
framed() { # file
    local LC_ALL=C rest n nl=$'\r\n\r\n'
    rest="$(cat "$1"; printf .)"; rest="${rest%.}"
    while [ -n "$rest" ]; do
        case "$rest" in "Content-Length: "*) ;; *) return 1 ;; esac
        n="${rest%%"$nl"*}"; n="${n#Content-Length: }"
        rest="${rest#*"$nl"}"
        [ "$n" -le "${#rest}" ] || return 1
        rest="${rest:$n}"
    done
}
if framed "$OUT" && framed "$OUT2"; then
    printf "  %-34s ok\n" "every length counts bytes"; pass=$((pass + 1))
else
    printf "  %-34s FAILED\n" "every length counts bytes"; fail=$((fail + 1))
fi

# A diagnostic must NOT be attributed to the temp file the server compiles, nor
# leak the compiler's own orb paths into the document's diagnostics.
if grep -qF 'orion-lsp-check' "$OUT"; then
    printf "  %-34s FAILED (temp path leaked)\n" "no temp path in output"; fail=$((fail + 1))
else
    printf "  %-34s ok\n" "no temp path in output"; pass=$((pass + 1))
fi

:
echo
if [ "$fail" = "0" ]; then
    echo "  lsp: all $pass checks ok"
else
    echo "  lsp: $fail of $((pass + fail)) FAILED"
fi
exit "$fail"
