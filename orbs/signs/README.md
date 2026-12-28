# signs

Small white arrows over the picture that show which ways something can be pulled. There are no dots and no lights to
look for: nothing is seen until a hand is over what it can pull, and then the arrows stand where the hand is.

```orion
use craft
use math
use signs

define main():
    l = looker(vec3(0, 3, 9), vec3(0, 1, 0), 1, 800, 600)
    roof = pull_signs(l, vec3(0, 2, 0), slides_along(vec3(0, 1, 0)), 1)
    print_line("{length(roof)} arrows, the first points {roof[0].way}")
```

- **`pull_signs`** takes the place and the `Slide` of a knob in [`craft`](../craft): two arrows for an axis, four for what
  is moved over the ground or along a wall, and one on each side that go opposite ways for what is turned. `large` and
  `clear` make those that are only there to be found smaller than the one under the hand.
- **`point_sign`** is one long arrow that stands on a place and points at it, for a hand that draws on the ground.
- **`draw_signs(edit signs, screen, all)`** draws them over the picture: last in the game's own `draw`, so that buttons lie
  over them. Keep one `new_signs()` with what else the game draws with.
- With [`handwork`](../handwork) there is nothing to choose: `hand_signs` gives all that a hand needs to see.

| | |
|---|---|
| which ways | `Sign` `pull_signs` `point_sign` |
| drawing | `Signs` `new_signs` `draw_signs` |
