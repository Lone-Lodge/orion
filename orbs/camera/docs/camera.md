# camera

Where one looks from, in a game or a film. It gives an `Eye` for
[`render`](../../render/docs/render.md) and is only values and sums: it reads no keys and draws nothing, so
it goes with any figure, any world and any way to steer.

```orion
edit c = new_camera()

# In every picture:
who = Filmed{at: feet, face: ahead, high: 1.62, speed: speed}
way = way_on_ground(edit c, stick.x, stick.y)              # where to walk
eye = from_behind(edit c, who, look.x, look.y, clear, s.step)
draw_scene(edit r, view(s, eye, day(9)), scene)
```

`clear` answers how far one gets from a place along a way before something is in the way:
`(from: Vec3, way: Vec3, far: f32) -> f32`. With [`physics`](../../physics/docs/physics.md) that is a `ray`
with some `wide`, and `(_a: Vec3, _b: Vec3, far: f32) -> f32: far` where nothing is.

| | |
|---|---|
| one who is looked at | `Filmed` |
| to play | `through_eyes` `from_behind` (`on_foot`, `over_shoulder`) `from_above` (`over_the_land`, `look_over`) `way_on_ground` |
| to tell | `shot_still` `shot_from` `shot_rail` `shot_close` `shot_over` `shot_two` `shot_round` `filmed` |
| who chooses | `choose_shot`, or a film: `cut_to` `play_film` `film_length` |
| for all | `glide_camera` `quake` |
| by phone | `hold_phone` `phone_again` `new_take` `record` `hand_at` |

## To play

- **`from_behind` is never inside a wall.** It comes nearer at once and goes back slowly, and with a wall right behind it, it goes up. `clear` must not be stopped by `who`: ask `physics` for a `ray` in `camera_layer`.
- **From one camera to another**: `glide_camera(edit c, 0.8)`, and the next one comes softly.
- **It is as fast with 30 pictures a second as with 240.**
- **`from_above`** is for a game of many. A small `fov` far away looks as if nothing got
  smaller with distance.

## To tell

A `Shot` says who is seen and how, in words of film, and is a record to change:

```orion
film = [
    cut_to(Shot{..shot_still(vec3(13, 2, 17), vec3(0, 2, 0)), push: 0.4}, 3),
    cut_to(shot_over(1, 0), 3),
    cut_to(Shot{..shot_close(0), lean: 0.06, by_hand: 0.8}, 2.5),
    cut_to(shot_round(1, 3), 5, glides: 2)
]
eye = play_film(edit c, film, at, [hero, friend], clear, s.step)
```

The eyes of the one who is seen are kept at `frame` in the picture, with room before the
face (`leads`), and the camera waits a little before it turns after (`slack`), as one who
holds it does. `blur` makes the rest soft. `at` is the game's time, so a film can stand
still or go slowly.

**A game that is played as a film** has cameras in its rooms and lets them choose:

```orion
now = choose_shot(edit c, shots, [hero], clear)
eye = filmed(edit c, shots[now], [hero], clear, s.step)
```

It takes the one that sees the hero best, keeps it a while, cuts at once when a wall comes
between, and would rather not have somebody who walks to the right walk to the left after
the cut. A stick that is held through a cut goes on the way it went.

## A phone as the camera

`hold_phone(edit c, alpha, beta, gamma, screen, dt)` takes what a page hears in
`deviceorientation`, and works with every camera here. How the phone was held first is
straight ahead. It is how the phone is turned, not where it is moved: phones do not know that.

A `CameraTake` keeps how the camera was held: `record` in every picture, and later
`c.hand = hand_at(take, at)`. It is a value to print into a file or change.

## What it does not do

- Cameras for 2D.
- Hear a phone in a window outside of a page: a program has to get the three numbers to it.
- Find out by itself what is said, so a film has its cuts from you.
