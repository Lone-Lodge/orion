# Battle on the table

Painted miniatures on a board: a badger, a fox, a boar, an owl and a golem that fall out of the air, walk
along two paths and fight for the crystal at each end. Towers fall stone by stone. `tabletop.or` is the whole of it, on the `mini` and
`render` orbs, and nothing in it is a picture or a model from a file. The page adds the cards, and `card_0.jpg` to `card_4.jpg` are
taken by the program itself.

```sh
orbit run examples/tabletop/tabletop.or                # in a window
orbit run examples/tabletop/tabletop.or -- count       # how large it is, and half an hour of battle
orbit run examples/tabletop/tabletop.or -- still 256 256 0 0.3 0.12 8 -10 card.png
orbit web examples/tabletop/tabletop.or
python3 -m http.server -d examples/tabletop 8099       # http://localhost:8099
```

In the window 1 to 5 choose who, a press on the near half drops them, a pull turns the board and the wheel
goes nearer. Blue plays by itself when nobody does.
