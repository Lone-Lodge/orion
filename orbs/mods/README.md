# mods

What players add to a game, and where they find it.

```orion
edit mods = mods_of("Magic")                  # the folder `mods` beside the game, and what was dropped on the page
rules = mod_text(edit mods, "magic.rules", embed "magic.rules", (t: text) -> text: err_msg(read_book(t)))
hat = mod_file(edit mods, "hat.glb", embed "hat.glb", (b: text) -> text: err_msg(read_glb(b)))
loop n in mod_notes(mods): print_line(spoken_note(n))
```

| | |
|---|---|
| [`mods`](docs/mods.md) | a folder or a .zip that changes a game |
| [`modmenu`](docs/modmenu.md) | the page "Mods" in the menu |
| [`lockbox`](docs/lockbox.md) | rules in a mod that can do no harm |
| [`modio`](docs/modio.md) | mods from mod.io |
| [`curseforge`](docs/curseforge.md) | mods from CurseForge |
| [`modstore`](docs/modstore.md) | for who writes a new place |
