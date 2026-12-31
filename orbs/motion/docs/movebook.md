# movebook

The movements a game has in files, for any body on two legs. A recording from a phone, a suit or a library on the net, or an action made in Blender, is
put in the folder `moves` of the game, and everybody can do it: the figure one steers, and every model with two legs, on arms and legs of their own length.

```
my_game/
    moves/wave.bvh        moves = "wave"
    moves/sword.glb       moves = "sword/Slash", one of several in the file
```

[`engine`](../../engine/docs/engine.md) reads the folder and [`adventure`](../../character/docs/adventure.md) has the one who walks do it, so in a game there is nothing to
call. `moves = "wave"` on the thing in the scene does it over and over, and once is an event:

```orion
send(edit world, PlayMove{to: hero, move: "sword/Slash"})
```

A game without any can bring in seven from the ring in the editor: wave, dance, sit, talk, yes, no and wait. Who sits needs something 0.45 metres high under them.

Who stands does it with all of the body. Who walks, runs or jumps does it with what is above the legs, and walks on.

## Made by hand

`moves/wave.move` is text. **Animate** in the editor writes it, and so can you:

```
from = "stand"
seconds = 1.2
keys = [
    (when: 0, part: "left hand"),
    (when: 0.6, part: "left hand", by: (0.1, 0.9, 0.2), bent: 0.2)
]
```

With `says = [(when: 0.4, says: "hit")]` the game is told when it comes there: `system struck(it: MoveSays): if it.says is "hit": ...`. For a recording, make a move that goes on top of
it and has no keys.

A key `goes` "soft" to the next, "straight", or "still" until it is there, and `slopes = [(of: "y", before: 0.8, after: 0.8)]` is how steeply a curve comes to it and leaves it, in a
second. `of` is `x`, `y`, `z`, `turn x`, `turn y`, `turn z` or `bent`. Nothing said is found by itself. In the editor all of it is pulled in the curves of the window Animate.

`from` is what lies under it: a move of [`posture`](posture.md), or a movement in another file, which is how a recording is put right. `part`, `by`, `turned` and `bent` are
as in a `PostureTouch`, for somebody 1.75 metres tall. Each part goes softly through its keys, and from the last to the first again.

## Several at once

```
moves = "dance + wave on left arm at 0.5"
```

Each lies on those before it. `on` is `upper body`, `arms`, `left arm`, `right arm`, `head` or `legs`, and nothing said is all of the body; `at` is how much of it is seen, 0 to 1. Each goes on
by itself: "dance + wave, idle on arms" waves once and dances on. `send(edit world, PlayMove{to: me, move: "wave on arms"})` lays one there once. One goes softly over into the next, and what is
taken away goes as softly. Models from Blender with other limbs do it too, with a bone and all that hangs in it: "Walk + Wag on bone Tail".

## In a program of your own

```orion
why = take_moves("wave", bytes)
choose move_held("wave", seconds, build, in_place: true):
    some(pose) then show(over_it(walking, stood_at(pose, figure), much, legs: 0))
    none then show(walking)
```

| | |
|---|---|
| the files | `take_moves` `take_model_moves` `moves_read` `moves_are_read` `moves_there` `moves_changed` `file_of_move` |
| one movement | `has_move` `move_lasts` `move_found` `MoveFound` |
| on a figure of `motion` | `move_held` `model_move_held` `stood_at` |
| on a model | `lend_move` |
| made by hand | `MadeMove` `MadeKey` `made_there` `keep_made` `take_made` `forget_moves` `made_as_text` `made_read` |
| its keys and what it says | `with_said` `with_key` `without_keys` `keys_moved` `key_times` `made_as_long` `part_keys` |
| its curves | `key_curves` `key_ways` `curve_at` `key_value` `with_value` `with_way` `with_slope` `slopes_at` `MadeSlope` |
| how it is held | `made_held` `made_move_at` `made_under` `move_looked_at` `any_move_seconds` |
| over what one does | `acts_on` `acts_said` `acts_nothing` `ActsNow` `over_it` `all_over` `is_acting` |

## Watch out for

- Two legs only. The bones are found by [`puppet`](puppet.md), by where they hang and what they are called.
- What the hips travel from first to last is taken away for who is steered, or it would be drawn beside where it is. A model that is a thing by itself travels as recorded.
- Hands meet things only where the recording had them.
- A .glb may hold a body too: only the bones are kept.
