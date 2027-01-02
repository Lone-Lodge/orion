# live_link

The live link between a scene's file, the running game, and whoever asks it: you or an AI.

```orion
define stand(before: Game, scene: Scene<Parts>) -> Game: ...     # puts a scene in the game
define parts_now(g: Game, path: text) -> maybe Parts: ...        # what a thing has now

edit g = stand(new_game(), embed "harbour.scene" as Scene<Parts>)
edit live: Bridge<Game, Parts> = open_bridge("harbour.scene", usual_port())
loop:
    if meet(edit live, edit g, stand, parts_now): step(edit g)
```

`tests/bridge` is a whole program to try it on. For a game in a window or a page,
[`play`](../../engine/docs/play.md) does all of this in one call.

- **From the file to the game.** Save the file in any editor, and what was changed in it is
  changed in the game a tenth of a second later. The rest goes on as it was. Files it uses
  are followed too. With a fault in the file the game keeps the scene it has, and says
  the line.
- **From the code to the game.** Under `orbit run`, change the game's own code and save. It is
  built beside the running game, and the new version takes over: same step, same places, same
  moments to go back to, and the window stays where it was. The scene is only stood again when `stand` has become another. While
  there is a fault in the code the game goes on as it was; the terminal and
  `orbit ask state` say what is wrong.
- **In a page too**, with `orbit run --page file.or`: code, files, pictures and `orbit ask`
  work as they do for a window. The page is served on this computer only.
- **From the game to the file.** `save_thing(edit live, path, parts)` writes the values that
  are other than the file says, `change_thing(edit live, path, field, value)` one of them,
  and `add_thing` and `remove_thing` a whole thing. Every
  other line stands as it was, comments too.
- **From whoever asks.** `orbit ask` talks to the program that is running:

```
$ orbit ask see gull
at = (7.4, 0, 4)
sails:
    speed = 1.5
    far = 12
# the file says at = (3, 0, 4)
$ orbit ask change harbour.mole wall.height 5
harbour.mole: wall.height = 5
```

| | |
|---|---|
| look | `state` `folder` `things [path]` `see <path>` `help` |
| change the file, and so the game | `change <path> <field> <value>` `add <path or .> <lines>` `remove <path>` `save <path>` `undo` `redo` |
| the game's other texts | `files [sort]` `read <file>` `write <file> <lines>` |
| the game's code | `files or` `read <file>` `propose <file> <lines>` `proposed` |
| go through what has changed | `changes` `agree [path [field]]` `put_back <path> [field]` `before on` |
| see it | `picture [name]` |
| turn and compare | `dials` `dial <name> <value>` `compare <name>` `compared`, see [`dial`](dial.md) |
| what takes time | `record on` `recorded` `level <layer> <level>`, see [`log`](../../log/README.md) |
| time | `pause` `go` `play` `rewind` `step [n]` `back [n]` |

`orbit mcp` hands the same to Claude and other AI tools as tools of their own, see [`mcp`](mcp.md).

- **Nothing wrong gets in.** A change is checked against the types before it is written. If
  it does not read, the answer says why, and the file is as it was.
- **Nor in the other texts.** `write` takes `ui/*.ui` and the files that the game's orbs read, as `.quests`, in a game on `engine` under `orbit run`. What the
  game cannot read is refused with its line. A `.ui` is code: the answer comes when the game is built with it, and if it does not build the file is
  put back. An orb that reads files of its own says so with a `system -> list of TextSort`.
- **Code waits for a yes.** `propose <file> <lines>` has the compiler try a `.or` file, and what does not build is refused with the reason. What does is
  shown to the person in the [`editor`](../../editor/docs/code_tool.md), and nothing is written before they say yes; `proposed` tells what they said. Several files go in one, a line
  `=== <file>` begins the next. Only the game's own files can be proposed.
- **A change can be undone**, `orbit ask undo`, a hundred of them. What somebody else
  has written in the file since stays; only the very same value is theirs, and the answer says so.
- **`changes` lists what is another** than when the program began, with who did it. `agree` takes a change off the list,
  `put_back` puts the scene back there and leaves the others. `before on` shows the game without them, so an AI takes a
  picture before and one after: `before on`, `picture before`, `before off`, `picture after`.
- **`rewind` goes back to where `play` was said**, or to the beginning. Pause and `play` again is still the same play.
- **`eye hall.lamp`** looks at a thing with an eye of one's own, and `eye game` gives the game's back. It is the
  [`editor`](../../editor/docs/editor.md) that answers, so a game on [`engine`](../../engine/docs/engine.md) has it.
- **Time goes back** since a game is a value: `back 60` is how it was 60 steps ago. The file
  stays as it is now, so change a wall, go back, and see what would have happened.
- **An AI can see the game.** `orbit ask picture before` answers `build/pictures/before.png`,
  which is what the game shows right then. Go back, change a wall, step as far again and take
  another, and there are two to lay side by side. The game gives it when it has drawn:

```orion
if picture_asked(live): give_picture(edit live, s.width, s.height, screen_pixels())
```

  `screen_pixels` is from `gpu`. Any list of pixels does, so a game without a window can
  draw a map of itself.
- **Questions of the game's own**: what the bridge does not know comes in `asked(live)`, and
  `answer` answers it. `ask_game` and `last_answer` do the same from inside the program, for a
  page or a line to type in.

## Not in what you hand over

The code that listens is linked in by `orbit run`, `debug`, `dev` and `test`, and by `build`
and `web` with `--live`. Any other build has none of it: no switch, file or setting can
open it, `meet` only answers true, and nothing is written. Only the same computer
can ask, and web pages that try are hung up on.

| | |
|---|---|
| in the loop | `open_bridge` `meet` `usual_port`, and `open_beside` `is_to_leave` for one more scene at the same time |
| to the file | `save_thing` `change_thing` `change_values` `change_all` `with_values` `add_thing` `add_written` `remove_thing` `undo_change` `redo_change` `hold_changes` `written_of` `add_copy` `read_alone` |
| templates from things | `make_template` `give_to_template` `template_of` |
| what has changed | `changes_of` `SceneChange` `agree_to` `agree_to_all` `put_back` `show_before` |
| what a thing has | `values_of` |
| what can be added | `templates_of` `template_values` `add_template` `can_stand` |
| what stands a scene | `stands_now` `BridgeStands`: which of its things are others than in the edition before |
| questions | `asked` `answer` `ask_game` `last_answer` `ask_bridge` |
| an AI let in by the program | `ask_for_helper` `helper_answers` `as_one_change` |
| pictures | `picture_asked` `give_picture` |
| files of text | `TextSort` `hear_texts` `write_texts` |
| code that is proposed | `hear_code` `tell_asked` `asks_again` |
| how it is | `bridge_step` `bridge_why` |
| no file, as in a page | `has_file` `give_scene` `write_scene` `settle_scene` `give_text` `bridge_text` |

## Watch out for

- **The game's value is written down when the code changes**, so it cannot hold a function.
  When one of its types has changed the game goes on with what it had, a new field is 0,
  `""` or `false`, and `back` does not reach to before the change.
- **Everything that changes is in the game's value**, or `back` does not take it back.
- **Moments take room.** The last 120 steps are kept, and one in 60 of those before. With
  100,000 objects that is about half a millisecond a step and 350 MB; set
  `live.most_kept` lower, or to 0 for none.
  When the code changes at most 16 MB of them go along, spread out over the same time.
- `none` cannot be written over a value that stands as a block in the file; take the
  lines out by hand.
- Two games at once need a port each: `orbit ask 4178 state`.
