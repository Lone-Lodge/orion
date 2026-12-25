# A room of light

A room with a red wall, a green wall and one door, to look at light that bounces in. The sun
comes in through the door and is thrown on from wall to wall, and takes their colours with
it, also from walls that are not in the picture. Slide the door shut and the room goes dark.
`room.or` is the whole of it, on the `render` and `shape` orbs; the bouncing is
`Render.bounce`.

```sh
orbit run examples/room/room.or                # in a window
orbit web examples/room/room.or
python3 -m http.server -d examples/room 8099   # http://localhost:8099
```

In the window the mouse turns, left and right turn the hour, up and down slide the door and
B turns the bouncing off and on.
