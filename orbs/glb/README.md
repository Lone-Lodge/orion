# glb

Models made in Blender, or in any other program that saves `.glb`, with their pictures and
their movements. Drawn with [`render`](../render/README.md), beside all that is made of
rules.

```orion
type State: render: Render, fox: Glb, foxes: GlbModel

define begin(_s: Screen) -> State:
    fox = model_in(embed "fox.glb")
    State{render: new_render(), fox: fox, foxes: on_card(fox)}

define frame(it: State, s: Screen) -> State:
    edit now = it
    runs = actor(vec3(0, 0, 0), stance(it.fox, "Run", s.time))
    draw_scene(edit now.render, view(s, eye_round(vec3(0, 1, 0), 0.6, 0.3, 6), day(10)), actors_of(edit now.foxes, [runs]))
    now
```

`embed` puts the file in the program when it is built. To read it while the game goes on, take
the bytes from [`assets`](../assets/README.md): `model_in(asset_or(files, "fox.glb", ""))`.

- **In Blender:** File, Export, glTF 2.0, and the format glTF Binary (.glb). Leave
  compression off. Every action becomes a movement with its name. Up is y here and ahead
  is z, and Blender's exporter turns it that way by itself.
- **What stands still**, thousands of times: `copies_of(tree, items)`, where `items` are as in
  `copies`. Their colour is laid over the model's own, so white leaves it as it is.
  That goes for light of its own too: a lantern painted black is put out.
- **What moves** is an `Actor`: a place, a turn, a size and a `Stance`. All in the list are
  drawn at once and the card bends their corners, so a crowd is cheap.
- **A `Stance` is a value.** `mix_stance(walk, run, 0.3)` is a third of the way from one to
  the other, which is also how one movement goes over into the next.
- **In a hand:** `held_at(fox, stance, "jaw")` is where a bone is, by its name in Blender.
- **On two legs?** [`puppet`](../puppet) lets it walk by the rules of `motion`, and puts its
  movements on the figures there.
- **As a shape:** `whole_mesh(house, at_rest(house))` is a `Mesh` for `physics` or `shape`,
  and `box_of` tells how large it is.
- **A file that is wrong never stops a program.** `model_in` says in the log what is wrong and
  gives a model with nothing in it. `read_glb` hands you the reason instead.

| | |
|---|---|
| read | `model_in` `read_glb` |
| hold | `at_rest` `stance` `mix_stance` `held_at` `movement_names` `movement_length` `add_movement` |
| draw | `on_card` `copies_of` `actor` `actors_of` |
| as a shape | `whole_mesh` `box_of` |

## What comes along

Shapes, colours, how rough and how much metal, light of its own, and the pictures for these,
as `.png` or `.jpg`; holes in leaves and what one sees through; bones with up to four to a
corner; movements of place, turn and size, straight, in steps or in soft bends.

## What does not

- Pictures of bumps (normal maps), colours painted on corners, and shapes that go over into
  one another, as faces do (shape keys).
- Files that are squeezed (Draco, meshopt), and `.gltf`, whose parts lie in files of
  their own. It says so.
- Lamps and cameras in the file.

A figure of 7,000 corners with a picture of 1024 x 1024 takes about half a second to read, and
nearly all of that is the picture.

`tools/screen_test.sh` reads and draws a model that Blender made, natively and in a page.
