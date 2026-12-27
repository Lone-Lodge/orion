# language

What a game says stands in files, one for each language, and is changed while the game goes on.
The words are data: a line can be written, mended or translated without touching the program.

## Try it without a window

Save this as `check.or` and run `orbit run check.or`.

```orion
use language

define main() -> number:
    l = languages(["language en = English\nplay = Play\nquit = Quit", "language ar = العربية\nquit = خروج"], "ar")
    require goes_left(l)
    require say_named(l, "play") is "Play"
    require say_named(l, "quit") is "خروج"
    0
```

A missing translation falls back through `otherwise` and then the first file.
If no file has the line, `say_named` returns the requested name. Check
`file_faults(l)` for gaps even when the fallback looks right.

For a type made entirely of names such as `type Line: play, quit`, use
`say_named` and `heard_named`. In generic functions the current compiler
passes those choices as numbers. Both `say` and `line_faults` report the missing name.
The typed example below includes choices with arguments, which carry their names.

## In a game

```
language sv = Svenska
otherwise en

play = Spela
sword = svärd
  is neuter
  the = svärdet
wolves(n):
  0 = Inga vargar
  one = En varg
  other = {n} vargar
taken(what) by what:
  neuter = {what.the as start} är taget
  other = {what.the as start} är tagen
```

```orion
type Line: play, sword, wolves(number), taken(Line)

edit lines = languages([embed "en.lines", embed "sv.lines"], "sv")
say(lines, wolves(3))                 # 3 vargar
say(lines, taken(sword))              # Svärdet är taget
choose_language(edit lines, "en")     # and the next picture is in English
```

The lines are a type of the game's own, so a line that is misspelled does not build.

## A file of lines

| | |
|---|---|
| `language sv = Svenska` | which language it is, and what it calls itself |
| `otherwise en` | where to look for a line that is missing here. The first language comes last of all |
| `play = Spela` | a line |
| `wolves(n):` | a line that differs, with a way for each case under it: a number, or `zero` `one` `two` `few` `many` `other` as the language counts |
| `taken(what) by what:` | differs by the trait of what is put in it; `by n, what` differs by both |
| `is neuter` | a trait of a word. Any name will do: gender, living or not |
| `the = svärdet` | a form of a word, asked for with `{what.the}`. `{what.n}` is the plural that goes with `n` |
| `{p as 2}` | with two decimals. Also `percent` `date` `short_date` `time` `weekday`, `start` for a capital first and `plain` for a number without gaps |
| `heard = sv/play.ogg` | the recording of the line |
| `# …` | for the one who translates |

Plurals, the point and gap in a number, its digits, months, days and the clock come from Unicode's CLDR
for 47 languages, in `assets/languages.txt`. A language that is not there counts as English does, with `other` alone.

## What there is

| | |
|---|---|
| begin | `languages` `add_language` `choose_language` `best_language` `computer_language` `language_names` `language_tags` |
| say | `say` `say_named` `number_in` `date_in` `goes_left` |
| hear | `heard` `heard_named` `recordings` `voice_language` `subtitle_at` |
| look after | `line_faults` `file_faults` `letters_of` `stretched` |

- **Without a wish** `languages` takes the language of the computer or the browser, or the nearest the game has.
- **`add_language`** takes a language more, or a few lines, while the game runs: from a mod, or a file that was changed.
- **`voice_language`** lets the voices be in one language and the words in another. `subtitle_at` cuts a long line in
  pieces that follow the voice. `with_lines` in [`film`](../film) gives a whole film the words of the language.
- **`goes_left`** is for menus: `ui.mirrored = goes_left(lines)` turns them around, see [`ui`](../ui).

## To find what is missing

`require line_faults(lines, play) is []` in a test finds lines nobody has written, plurals the language needs, things that
are never said, holes with the wrong name and what no longer belongs. A game that is let go anyway says the line in the
next language.

`stretched` adds a language `xx`, where every line is longer and strange. What is cut off there has no room
for German, and what is still in plain letters is not in the files. `letters_of` is what a font has to hold, and
`tools/font_for.py` makes one with just those.

## What it does not do

- It translates nothing.
- `date_in` shows the time of Greenwich. Add the seconds of the place.
- A program for Mac that is started from Finder, and an app on Android, are not told the language of the computer
- Hindi, Bengali and others whose letters change places are not among the 47, and `typeface` does not draw them right.

`node tools/languages.js` makes the data anew.

## Windowless example

The first language is the final fallback. Missing names are returned as text;
use `line_faults` to find missing translations before shipping. `goes_left`
tells the UI when to mirror its layout. A type with only payload-free
variants currently needs `say_named` to look up a line by name.

<!-- game-parts-example -->

```orion
use language

type Line: play, quit, wolves(number)

define main() -> number:
    edit lines = languages(["language en = English\nplay = Play"], "en")
    require say_named(lines, "play") is "Play"
    print_line(line_faults(lines, play))
    0
```
