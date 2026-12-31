# signs

Small white arrows over the picture that show which ways something can be pulled. There are no dots and no lights to
look for: nothing is seen until a hand is over what it can pull, and then the arrows stand where the hand is.

```orion
use building
use math
use editor

define main():
    l = looker(vec3(0, 3, 9), vec3(0, 1, 0), 1, 800, 600)
    roof = pull_signs(l, vec3(0, 2, 0), slides_along(vec3(0, 1, 0)), 1)
    print_line("{length(roof)} arrows, the first points {roof[0].way}")
```

- **`pull_signs`** takes the place and the `Slide` of a knob in [`craft`](../../building/docs/craft.md): two arrows for an axis, four for what
  is moved over the ground or along a wall, and one on each side that go opposite ways for what is turned. `large` and
  `clear` make those that are only there to be found smaller than the one under the hand.
- **`point_sign`** is one long arrow that stands on a place and points at it, for a hand that draws on the ground.
- **`way_sign`** is one broad arrow that lies the way it points in the world, out of a wall for one.
- **`Chalk`** is a white line that lies on what the hand is about, thinner towards its ends, or dashed, or with a dot at
  each end for a measure. `chalk_seen` makes one of places in the world. **`draw_chalk`** draws them, out from the hand to
  both sides in a fifth of a second, each time that one is about something new.
- **`draw_signs(edit signs, screen, all)`** draws them over the picture: last in the game's own `draw`, so that buttons lie
  over them. Keep one `new_signs()` with what else the game draws with.
- With [`handwork`](../../building/docs/handwork.md) there is nothing to choose: `hand_signs` and `hand_lines` give all that a hand needs to see.

| | |
|---|---|
| which ways | `Sign` `pull_signs` `point_sign` `way_sign` |
| lines | `Chalk` `chalk_seen` `draw_chalk` |
| drawing | `Signs` `new_signs` `draw_signs` |
