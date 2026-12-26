# actor

A person made by hand for film, who looks at you, feels and speaks: Einar, by Blender Studio. For people made of numbers, as
many as you like, see [`face`](../../orbs/face).

> Einar (CC-BY) Blender Foundation | studio.blender.org

That line must be seen wherever he is seen. See [LICENSE-einar](LICENSE-einar).

```orion
use actor
use face

edit s = new_stream(256)                         # once, after the card has started
edit him = einar(edit s)
look = actor_look()
edit f = new_face(7)

# A step
feel(edit f, Feelings{..calm, afraid: 0.8}, 0.3)
look_to(edit f, door)
live(edit f, head_at, quat_none(), dt)

# A picture
loop came in stream(edit s): grow_actor(edit him, came)
face = as_pulled(pull_names, f.pulls, atan2(f.gaze.x, f.gaze.z), atan2(f.gaze.y, f.gaze.z), head_turn(f, quat_none()), {"scared": f.feels.afraid})
draw_scene(edit r, v, drawn_actor(edit s, him, here, v, look, 1, some(face), r.height))
```

- **`drawn_actor(edit s, him, at, view, look, share, face, tall)`** draws him with his feet at `at`. `share` below 1 draws fewer hairs:
  change it seldom and in one step, or hair that comes and goes is seen as flicker. `tall` is how many pixels high the picture
  really is, `r.height` of the `Render`: hairs are thinner than a pixel, and have to know.
- **`as_pulled`** gives him the face of a `LivingFace`. The last argument is how much there is of the whole faces that were made for
  him by hand: `content`, `sad`, `angry`, `shout`, `scared` and `squeezed`.
- **`ActorFace`** says it muscle by muscle instead, by `muscle_names`.
- **`grow_actor(edit him, came)`** takes in what has come. At first he is a coarse head of 3,000 triangles and 2,200 hairs with
  small pictures, 0.6 MB in the program. The rest lies beside it, and comes when somebody is near: see
  [`stream`](../../orbs/stream).
- **`einar(edit s, false)`** has no collar and sweater, for one who has a body: put him on it with `on_body(joint, chest)`.

## How it is done

- **Skin**: colour, pores and shine from his pictures. Each muscle moves the skin and draws its own wrinkles, six kinds of them.
  Red light goes farther into skin than blue, so shadows have warm edges.
- **Light**: nine numbers in each corner of the skin say from which ways light gets there, past his nose, hat, collar and beard. So
  lamps that throw no shadows do not shine through him. Several lamps close together are one large, soft light.
- **Hair**: 48,000 hairs, sorted from far to near and laid over each other. A hair is drawn a pixel wider than it is and covers
  less, so it glides from pixel to pixel. A shine nearer the root is white, and one farther out has the colour of the hair.
- **Eyes**: light is bent in the clear skin before the iris and gathers on its far side.
- **Hat**: 60,000 fibres of wool stand on it.

`make/` holds the scripts that brought him here from Blender Studio's file, in this order: `moves.py` (and once more with `faces`),
`pack.py`, `pack_face.py`, `seen.py`, `slim.py`, `jpg.py`, `steps.py`.

Not there: tears, sweat, and hair that moves in the wind. All of him is 20 MB of files, and none of it is fetched before it is seen.
