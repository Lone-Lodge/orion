# save

A whole game kept under a name, and opened again: tomorrow, or in a newer version of the
game. In a program it is a file, in a page the browser keeps it.

```orion
choose save_game("Island/evening", game):
    ok(_done) then say("Saved.")
    error(why) then say(why)

choose load_game("Island/evening", new_game(), []):
    ok(kept) then game = kept
    error(why) then say(why)
```

- **The game is one value**, so there is nothing to list or to forget: all that is in `game`
  is kept, worlds, columns and ids too, and comes back as it was. What cannot be kept, such as
  a function, is refused when the program is built.
- **A save is whole or not made.** The new file takes the place of the old when all of it is
  on the disk. One that somebody has cut or changed is told as such, and never read halfway.
- **The one before it is kept too.** If the disk or a cloud has hurt the last, `load_game` opens that one instead, and
  `opened_older` says so. What was hurt is set aside when the game is saved the next time. Not in a page.
- **`save_soon` does not wait for the disk**: for what is saved by itself while somebody plays. It is there before anybody
  opens it, and before the program ends.
- **Any name will do**, `game/save`, as the one who plays has written it.

## When the game has changed

Fields are found by name, so they may change places, go away, or have another kind of number,
and a type may have another name. What a saved game is too old to know of comes from
the new game that `load_game` is given. That leaves two things to say, in a list that grows with
the game:

```orion
changes = [
    "Monster.hunger = 0.5",         # new, in something there are many of
    "Monster.health was hp",        # has another name now
    "Tile.water was lake",          # and so for a choice
]
choose load_game("Island/evening", new_game(), changes): ...
```

What is not said is not guessed. The answer is an error that names the line to write, and the
saved game stays as it was:

> `Monster.hunger` is new, and this saved game is from before it; say what it was then, as in
> "Monster.hunger = 0"

A new `maybe` is `none`, and a new list or table is empty. A game with `engine` gets this
tried by itself: `orbit package` lays a new game as that version keeps it in `saves`, and `orbit test` opens them all,
so that a forgotten line is found by you and not by somebody who plays.

A saved game that did not open is not lost when the game goes on without it. The first
`save_game` under the same name sets the old one aside, as `Island/evening (not opened 1)`, and a later version that has
the missing line opens it by that name.

## In between two builds

`saved_bytes(game)` gives the same bytes without a file, and `from_saved(bytes, fresh, changes)`
reads them. `carried_over(bytes, fresh)` is for a game that goes on in a new build of itself while
it is worked on: it says 0, `""`, `false` or the first choice where `load_game` would ask.

| | |
|---|---|
| files | `save_game` `save_soon` `load_game` `opened_older` `saved_games` `has_saved_game` `remove_saved_game` `saves_folder` |
| bytes | `saved_bytes` `from_saved` `carried_over` |

## Good to know

- The files are in `%APPDATA%\Island` on Windows, `~/Library/Application Support/Island` on Mac and
  `~/.local/share/Island` on Linux, or under `ORION_SAVES` if that is set.
- In a page all that is smaller than a megabyte shares room for about nine. What is larger goes in the
  browser's database, where there is room for much more: it can be opened a moment after the page has
  started, and `save_game` answers before it is there. A browser that is told to forget does.
- `save_game` waits for the disk. 100,000 objects, 3.5 MB, take about 10 ms to save, 20 to open, and
  0.8 s the first time after their type has changed (cloud Linux).
- What `pack` gives is smaller, but is only read by a program with the very same types.
