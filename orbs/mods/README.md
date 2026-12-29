# mods

What a player adds to a game: a folder or a .zip that changes its settings, words, looks, sounds,
models and rules, without anybody touching the program.

```orion
edit mods = mods_of("Magic")                  # the folder `mods` beside the game, and what was dropped on the page
rules = mod_text(edit mods, "magic.rules", embed "magic.rules", (t: text) -> text: err_msg(read_book(t)))
hat = mod_file(edit mods, "hat.glb", embed "hat.glb", (b: text) -> text: err_msg(read_glb(b)))
loop n in mod_notes(mods): print_line(spoken_note(n))
```

```
mods/winter/
    mod.config          title = "Winter"
    magic.rules         ability fire:
                            wait = 0.1        # the rest of `fire` stays as it was
    sounds/step.wav     # instead of the game's own
```

- **A mod says only what differs.** A text that `config` reads, such as settings, words, a look, scenes and
  rules, is laid over the game's own with `laid_over`: a thing that is there is changed, one that is not is
  new, and `remove` takes one away. Any other file takes the place of the game's own.
- **What the game says it can use is all that gets in.** The last argument tells what is wrong with a file,
  or "". A file that is wrong is left out and told with its line, and the rest of the mod and the game go on.
- **The last one holds.** Where two mods say the same thing differently `mod_notes` tells which and where.
- **A mod can do nothing but be read.** It holds no code. The game asks for a file by its name in the mod,
  and the name is looked up in a list of what the mod brought, never on the disk: paths that lead out are refused,
  links are passed over, a .zip may not grow past 256 MB, and a text cannot `use` another file.

## `mod.config`

Every mod has one. It may be empty.

| | |
|---|---|
| `title` `about` `by` `version` | for the one who chooses |
| `titles = {"sv": "Vinter"}` `abouts` | the same in other languages; `mod_title(m, "sv")` |
| `name = "winter"` | what other mods call it. Else it is the name of the folder or the .zip |
| `after = ["storm"]` | comes after that one if it is there, and knows that it changes the same things |
| `needs = ["storm"]` | is not used without it |

## What there is

| | |
|---|---|
| find | `mods_of` `take_given` (once a picture, for what is dropped on a page) `bring_mod` (from files the game has) |
| from elsewhere | `take_folders`: those that lie in folders of their own, as what [`workshop`](../workshop) brings. Each has a number, `item`, and is the player's to leave where it was got |
| read | `mod_text` `mod_file` `mod_files` (all in a folder: more levels, songs, languages) |
| choose | `switch_mod` `move_mod` `remove_mod` `mod_order` |
| tell | `mod_notes` `spoken_note` `mod_title` `mod_about` |
| make | `facts_of` for `mod.config`, and then `pack_mod` for a .zip or `lay_mod` for a folder among the saved games |

What the player chose, and what was dropped on the page, is kept with `save` and is there the next time.
What was decided of a mod that is away for a while holds when it is back. After a change the game asks for its files again. `Mods.all` is the list to show, with `on` and `why`.

## What the game has to see to

- Rules and numbers may be read and still be mad. `ability` stops rules that set each other off without end;
  a game that makes things because a rule says so should count how many.
- A model may be heavy. Refuse one with more faces than the game can draw.
- In a window nothing can be dropped yet. The player puts the folder or the .zip in `mods` beside the program.
