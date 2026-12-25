# The archipelago

A small strategy game: seven ships carry goods from the harbour to five villages, and the
lights go on where they have got what they asked for. It shows what the orb `ui` has for
games with much to keep in order.

```sh
orbit run examples/harbours/harbours.or                # in a window
orbit run examples/harbours/harbours.or -- read        # the windows as an AI reads them
orbit web examples/harbours/harbours.or
python3 -m http.server -d examples/harbours 8099       # http://localhost:8099
```

- **Load**: drag goods between the store and a ship in the harbour's window. The village's
  window does the same at the other end.
- **Sail**: drag a rectangle over the ships or press one, then press the water or an island.
  The right button, or a finger that stays on a ship's card, gives more to choose from.
- **Look around**: the wheel, W A S D, or a press on the small map.
- **Folket** is a list of ten thousand people, with search and tabs. Only the rows that are
  seen are made.

The islands, the sea and the small map come from one function, `land_at`: on the graphics
card for every pixel, and on the processor for the map.
