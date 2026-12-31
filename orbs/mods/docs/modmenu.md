# modmenu

The page "Mods" in a game's menu. The player turns [`mods`](mods.md) on and off, says which holds where two change the same thing, takes them
away, and looks for more in every place the game knows, such as [`modio`](modio.md), [`curseforge`](curseforge.md) and [`workshop`](../../steam/docs/workshop.md).
It is the same page for all of them.

```orion
use mods

rules = ModRules{version: 1, oldest: 1, opens: [ModOpen{path: "walls.txt", says: "how high the walls are", faults: wall_faults}]}

define menu_places() -> list of MenuPlace: [mod_page("Glade", rules, [modio(1234, "the key of the game", "https://mod.io/g/glade")])]
```

The game reads its files through the mods, again each time `mods_turn()` is another number:

```orion
if mods_turn() is not read_at:
    edit mods = mods_now()
    walls = mod_text(edit mods, "walls.txt", walls_as_made, wall_faults)
    keep_mods(mods)          # what was wrong in a file is told on the page
```

With a fourth argument, `mod_page("Glade", rules, places, "castles/*.castle")`, the player can give away what they have built. The game as it is kept becomes
that file in a mod, saved as a .zip for a friend or shared to a place, with the last photo they took in the game. `good_files(edit mods, "castles")`
gives those of others, and `more_begins` in `start_game` puts them under "New" in the menu.

- **Without places** the page has the player's own mods, and tells how a folder or a .zip is laid in.
- **A place that asks something first**, such as mod.io's terms, asks it on its own tab, with all of its words and links above the yes. Nothing is
  looked for there before it has its answer.
- **A mod that is left out** says why at the bottom of the page.
- **The mods are the player's**, not a part of the saved game. They hold in every game that is begun.
- English, and Swedish when the game's menu is.

`mod_page`, `mods_now`, `keep_mods`, `mods_turn`.
