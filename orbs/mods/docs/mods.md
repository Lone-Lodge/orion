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
- **A mod can do nothing but be read.** Only a game that opens files with code for [`lockbox`](lockbox.md) lets one hold rules of its own, and those
  reach no more than the game lends them. The game asks for a file by its name in the mod,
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
| `made_for = 3` | the version of `ModRules` it is made for. Else 1 |

## What a game opens

```orion
rule_mods(edit mods, ModRules{version: 3, oldest: 2, opens: [
    open_file("magic.rules", "What each spell does", (t: text) -> text: err_msg(read_book(t))),
    open_folder("castles", "A castle in each file", castle_faults)]})
```

A mod made for a newer version than `version`, or an older one than `oldest`, is not used, and is told. So is a file that the game never
reads. Raise `version` when something that mods could rely on is another than before, and `oldest` when the old ones no longer hold.

## Places where players share

A `ModSource` is a place such as [`modio`](modio.md), [`curseforge`](curseforge.md) or Steam's [`workshop`](../../steam/docs/workshop.md): an orb of its own, and only in the games that use it. The game does the same
for all of them:

```orion
loop place in places: if hear_source(edit mods, place, edit told): read_files_again()     # once a picture
why = share_mod(mods, place, "my castle", mod_facts("My castle", by: "Åsa"), {"castles/mine": castle}, picture: png)
```

- What comes from there is a mod like any other, with its number in `item` and the place in `from`. It is the player's to leave where it was got.
- `place.asks()` gives what the player has to answer first, such as an e-mail address to sign in with, and `none` when there is nothing. Show
  all of `says` and `links`, and hand what is written to `place.answer`. A page that does this works for every place.
- `place.look_for(words)` looks for more, `place.found()` has them after a while, and `place.want(item, true)` has one come. Where `place.shares`
  is false something new is put up on the place's own page, `place.see(0)`.
- `place.terms` is to be read beside the button that shares. `told` says how it went: `shared(item, says)` or `not_shared(item, why)`.
- What is shared again under the same name is the same one there, and all who have it get the new one.

## What there is

| | |
|---|---|
| find | `mods_of` `take_given` (once a picture, for what is dropped on a page) `bring_mod` (from files the game has) |
| open | `rule_mods` `ModRules` `open_file` `open_folder`: what the game lets them change, and in which version of it |
| share | `ModSource` `hear_source` `share_mod` `shared_number` `take_folders` `ModAsk` `ModsFound` `open_mod_page`: places where others share theirs |
| read | `mod_text` `mod_file` `mod_files` (all in a folder: more levels, songs, languages) `good_files` (those of them that `faults` in what the game opens finds nothing wrong with) |
| choose | `switch_mod` `move_mod` `remove_mod` `mod_order` |
| tell | `mod_notes` `spoken_note` `mod_title` `mod_about` |
| make | `mod_facts` for `mod.config`, and then `pack_mod` for a .zip or `lay_mod` `unpack_mod` for a folder among the saved games |

What the player chose, and what was dropped on the page, is kept with `save` and is there the next time.
What was decided of a mod that is away for a while holds when it is back. After a change the game asks for its files again. `Mods.all` is the list to show, with `on` and `why`.

## What the game has to see to

- Rules and numbers may be read and still be mad. `ability` stops rules that set each other off without end;
  a game that makes things because a rule says so should count how many.
- A model may be heavy. Refuse one with more faces than the game can draw.
- In a window nothing can be dropped yet. The player puts the folder or the .zip in `mods` beside the program.
