# curseforge

[CurseForge](https://www.curseforge.com) as a place where [`mods`](mods.md) come from. The player looks for mods inside the game, and those
they choose come in while it goes on. There is nothing to sign in to: what they have chosen is kept in the game.

```orion
place = curseforge(432, "the key of the game", "https://www.curseforge.com/glade")
edit mods = mods_of("Glade")
edit told: list of ModNews = []

place.look_for("castle")                         # and place.found() has them when it no longer `waits`
place.want(item, true)

# once a picture
if hear_source(edit mods, place, edit told): read_files_again()
```

- **The file its maker has chosen** is the one that comes, when CurseForge has approved it. A maker can say that only CurseForge's own
  program may fetch theirs, and then nothing comes.
- **It asks what is new** every ten minutes, and at once when the player chooses.
- **What the player has stays theirs** when it is taken away there, until they say no to it.
- **Something new is put up on CurseForge's own page**, `place.see(0)`: it has no way to do it from a game, so `place.shares` is false.

## Before a game is let out

The game's maker opens an account at CurseForge for Studios, accepts its terms, makes the game there and gets its number and key.

## Watch out for

- **CurseForge itself has not been tried**, only the stand-in of `tools/curseforge_test.sh`.
- Requests need `curl`, as in [`outside`](../../net/docs/outside.md): nothing comes in a page or on Android.
- The key of the game can be read by whoever has the game.
