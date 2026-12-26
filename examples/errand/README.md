# The dark lighthouse

An evening on an island, in Swedish. Rut asks for help, Ask sells, a wolf stands in the way, and in
the end there is light. It shows `inventory`, `quest` and `dialogue` together with `widgets`.

```sh
orbit run examples/errand/errand.or             # in a window
orbit run examples/errand/errand.or -- check    # plays it through both ways, and says what is wrong; nothing is good
orbit web examples/errand/errand.or
python3 -m http.server -d examples/errand 8099  # http://localhost:8099
```

- **A and D** go, **E** does what stands there, **I** is the bag and **O** the settings, where every
  key can be chosen anew. A mouse, a finger or a pad does the same: press where to go.
- **`errand.goods`**, **`errand.quests`** and **`errand.talks`** are the game. Give Ask something new to
  say or to sell, and nothing in the program changes.
- **`known`** in `errand.or` is all that joins the three: the one question they ask the game.
- What was done is kept until next time. "Börja om" in the settings is held down to forget it.

Letters and icons are those of `examples/looks`, with their licences.
