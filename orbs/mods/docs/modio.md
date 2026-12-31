# modio

[mod.io](https://mod.io) as a place where [`mods`](mods.md) come from and are shared, for a game that is sold anywhere. The player signs in
once inside the game. What they subscribe to is there while the game goes on, and what they have made is shared from it.

```orion
place = modio(1234, "the key of the game", "https://mod.io/g/glade")
edit mods = mods_of("Glade")
edit told: list of ModNews = []

# once a picture
if hear_source(edit mods, place, edit told): read_files_again()

# until nothing more is asked: a yes, mod.io's terms with the e-mail address, and the code from the letter
choose place.asks():
    some(q) then show_question(q)        # and place.answer(what was written) when `q.yes` is pressed
    none then show_mods()

why = share_mod(mods, place, "my castle", facts_of("My castle", "By the sea"), {"castles/mine": castle}, picture: png)
```

- **Nothing is sent to mod.io before the player has said yes** to the first question. The one about the e-mail address holds mod.io's own
  words, buttons and links, which it asks every game to show.
- **Only what mod.io has looked through** and found no harm in is fetched. One that cannot be opened, or that leads out of its folder, is left
  out and told in the log.
- **Without the net** the game has what came before.
- **Looking for more** (`place.look_for`, `place.found`) works before signing in. `place.want` subscribes.
- **It asks what is new** once a minute, and every five seconds for a while after `place.see`, which opens mod.io's page.
- **A new one needs a picture** of at least 512 x 288, and a name of at most 50 letters.
- `place.leave()` signs out, and takes away what came from there.

## Before a game is let out

- The game's maker makes the game at mod.io, accepts its terms and gets the number and the key. The key only reads, and is meant to be in the
  game. mod.io can take it back.
- mod.io asks that its name is shown where its mods are: `place.name`.
- `at: "https://api.test.mod.io/v1"` is mod.io's own service for trying things out, with a number and key of its own.

## Watch out for

- **mod.io itself has not been tried**, only the stand-in of `tools/modio_test.sh`.
- Requests need `curl`, as in [`outside`](../../net/docs/outside.md). In a page and on Android nothing comes, and in a page `place.why()` says why.
- The player's key lies among the saved games, readable by whoever can read those.
