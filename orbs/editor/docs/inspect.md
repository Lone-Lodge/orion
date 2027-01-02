# inspect

Look inside a game while it runs: its things as a tree, and what each is made of. Press a
thing in the picture and it is found in the tree, or the other way round. Change a value and
see it at once.

```orion
play_open(title: "The cove", ..., sights: sights)       # instead of `play_game(title: "The cove", ...)`

define sights(g: Game, s: Screen) -> Sights:
    eye = eye_now(g)
    boxes = loop b in g.boats: collect thing_box(b.path, b.at, vec3(2, 1, 5))
    Sights{from: eye.from, at: eye.at, up: vec3(0, 1, 0), fov: eye.fov, boxes: boxes}
```

`sights` is all it has to be told: the eye the picture is drawn with, and a box around each
thing that can be seen. `thing_box_round` makes the box of a thing that is only made of others,
as a house of walls and a roof.

**F1**, or `Look inside` in the corner, opens it.

- **Press** a thing to choose it. Pressing once more takes what is behind it, or what it is
  made of. A press goes to the game too, except on what is chosen and its arrows.
- **Choose several** with Shift or Ctrl held, in the picture or in the tree, and once more to let one go. They are moved, turned, sized, copied and
  removed together, as one change to undo, and a value that is changed is changed in them all.
  Ctrl A chooses all, and Ctrl Shift A all that are alike: from the same template, or else with the same model, form or name.
- **End**, or Set down in the ring, puts each of what is chosen on what is under it, the lowest first, or on the ground: also on
  a hill, when the game has told `ground_is`.
- **Pull** a thing along the ground right away, without choosing it first: a thin box shows which one the mouse
  would take. What fills the picture stays, and one looks round it. A finger chooses first.
- **Pull** the arrows of what is chosen, which are there while the mouse is near it, or the white round in its middle along
  the ground. That needs a part called `at`, a `Vec3` that counts from what the thing is under. An arrow that points at the
  eye fades out, and while one handle is pulled the others are gone.
- **Turn** it by its rings, which show how far as a piece of a cake, and **size** it by the small boxes past the arrows, the white one all ways at once. That needs the parts
  `turned` and `tilted`, a part of a whole turn about the way up and the way to its right, and `size`, a `Vec3`.
- **Values** stand in groups, as Place, Light and Surface, that fold. They go by their type: numbers are dragged sideways or written, also as a sum
  (`2+1.5`, `3/4`), with Tab to the next and Esc for how it was. A light has its strength beside its colour. A turn is
  in degrees, a colour is seen, a model is chosen by its picture, and one of several among them. A part whose name has `colour` or `paint` in it is a
  colour. The chain beside a size changes its sides together, the bent arrow has a value as it is by itself, and **Add** lists all that the thing does
  not have. Names, groups and ends of all this are in [`values.told`](values.told), and what is not there, as a value of the game's own,
  has its name and its group from the type.
- **Everything is written in the scene's file**, with [`live_link`](../../live_link/docs/live_link.md): the
  comments stay, a wrong value is refused with the reason, and `Undo` takes back a hundred
  changes. `Keep` writes how the game has it now, as where a boat has sailed.
- **Time** stops, takes one step, or goes back a second.
- **What the game made itself**, and only told of in `sights`, is there to look at but not
  to change.

It works in a window, in a page and on a telephone, where it takes the lower part.

| | |
|---|---|
| a whole game | `play_open` |
| what a field can be, with pictures | `tell_choices("model", "form", names)`, where `toolbelt` has a picture called `form oak` |
| what the game tells | `Sights` `ThingBox` `thing_box` `thing_box_round` |
| in a loop of your own | `Inspector` `new_inspector` `Snaps` `no_snaps` `step_forward` `next_turn` `place_in_steps` `look_inside` `draw_inspector` |

The engine's [`editor`](editor.md) is made of the same pieces, `look_at_things`, `tree_part`, `tree_menu`, `values_part`,
`do_inside` and `pull_in_picture`, and a game on [`engine`](../../engine/docs/engine.md) has that and needs none of this.

In a loop of your own, call `look_inside` once a picture before the steps, with the bridge, and give
the game the screen it answers; call `draw_inspector` when all else is drawn.

## In the plane

`Sights{..., in_plane: true}` is a game in the plane, seen straight from before with all that stands in it at z 0. Then there are two arrows and a square to
pull, one ring to turn by, no tilt, and places and sizes are written with two numbers. `ThingBox.goes` is below 1 for what lies far behind and goes by
slower: it stays under the hand all the same. Where several lie over one another a press takes the smallest, and what is far behind last.

## Watch out for

- **In a game that is handed over there is nothing to open**, as there is no bridge. A page of
  your own shows it when it is built with `orbit web --live`.
- **A box is all it knows of a shape**, so a press in the corner of a box takes a thing that is
  round. The ground does not hide what stands on it.
- The tree is put in order anew for each picture while it is open.
