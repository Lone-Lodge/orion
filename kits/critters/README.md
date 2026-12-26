# critters

Five painted animals that fight for two teams, and all it takes to build them a field. On top of
[`mini`](../../orbs/mini) and [`render`](../../orbs/render), without a picture or a model from a file.

```orion
toys = new_toys()                                  # once: it takes a moment to make them

edit folk: list of Copy = []
stand_critter(edit folk, toys, Critter{kind: 0, at: at, way: ahead, paint: team_paints[0], size: 1.4, beat: 1.2, doing: Acting.walking, since: 0, stride: gone, hurt: 9, left: 1, seed: 1, on_foot: false}, time)

edit things: list of Copy = []
put_toy(edit things, toys, Toy.oak, vec3(4, 0, 2), quat_none(), vec3(1, 1, 1), vec3(0.4, 0.65, 0.2))

paint = new_paint()
scene = [in_paint(copies(toys.folk.model, data(folk), matte), paint), in_paint(copies(toys.props.model, data(things), matte), paint)]
```

- **Kinds** are 0 badger, 1 fox, 2 boar, 3 owl, 4 golem. They take the colour of their team.
- **A `Critter` has no memory**: say what it is `doing` and for how long, and it stands so.
- **All that lives is one list to the card, and all that stands another**, however many there are.
- **A tower** is `tower_parts()`, each put with `stand_part`. When it falls, `fallen_part` says where each stone is.

`examples/tabletop` and `examples/arena` are made with it.
