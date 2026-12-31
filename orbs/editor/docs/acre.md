# acre

The land of a scene, shaped with the tool **Build** in the editor while the game goes on. Hills, rivers, lakes and woods are drawn beside walls and
houses, with the pens of [`terrain`](../../terrain/docs/terrain.md), and all that is built follows: a house goes up with the hill under it, and a road goes on a bridge
over a new river.

```orion
use editor
use engine
use terrain

# In `before_start()`: the land it begins with, and what one builds with on it. `my_kit` gives a `Masonry` of `mason`.
build_on_land(new_terrain(11), (land: Terrain) -> Masonry: my_kit(land))

# In what the game has: `acre: Acre`, with `new_acre()`. In its step, before `firm_up` and `go_by`:
acre_up(edit g.acre, edit g.walk.who, edit g.walk.bodies, edit g.walk.space, g.walk.eye.at)
acre = g.acre
lift_all(edit g.walk, (p: Vec3) -> f32: acre_rose(acre, p))
water_at(edit g.walk, acre_water(g.walk.eye.at))

# In what it draws with: `land: AcreDrawn`, with `new_acre_drawn()`. In each picture:
ground = acre_drawn(edit art.land, g.things, g.walk.eye, s.step)
show_things(edit art.shown, g.things, s, g.walk.eye, also: ground + acre_waters(art.land))
```

A line of the land is a thing in the scene's file as a wall is, and is changed, copied and undone in the same way:

```
thing hill:
    at = (10, 0, -70)
    line = (kind: "ridge", points: [(-60, 0, 6), (0, 0, -8), (50, 0, 4)], high: 22, wide: 64)
```

| | |
|---|---|
| what one builds with | `build_on_land` |
| to stand on | `Acre` `new_acre` `acre_up` `acre_rose` |
| to see | `AcreDrawn` `new_acre_drawn` `acre_drawn` `acre_waters` |
| to ask | `acre_land` `acre_high` `acre_water` |

- **One pen shapes the land.** Draw, and there is a mound or a mountain by how long the line is; pull one that is there up, down, or to the sides
  for a gentler slope.
- **Nobody falls through.** Who stands where the land rises goes up with it. The ground to stand on is nine squares of 24 metres that go along
  with somebody and are written over, so a long walk takes no more memory than a short one.
- **Steep ground is rock.** From some 30 degrees it sticks out of the slope by itself, as [`thrive`](../../foliage/docs/thrive.md) has it, and more of it the steeper it is
  pulled. It is there to stand on, and gone when the slope is made gentle or built on.
- **What a hand moves is seen in every picture.** A house or a wall stands at the hand at once, and the ground under it is made again when
  the hand rests. A hill, a river and a road are seen when their ground is made, a few pictures after the hand.
- **Only what is near a change is made again**, both of the land and of what stands on it.

## Watch out for

- There is one land in a program. What lies far from the one that `acre_up` is told of has no ground to lie on: hold it still, or call `acre_up` for the one who is there.
- Things that are no lines, as a barrel with a `form`, stay where they are when the land rises.
