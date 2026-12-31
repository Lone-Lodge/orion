# world

Many objects at once, and what each of them is made of. Games call it ECS: objects
are ids, their data lies in one column a kind, and a system goes over everybody that
has the right parts, on all cores.

```orion
type Game: who: World, at: Column<Vec3>, speed: Column<Vec3>, fuse: Column<f32>

edit g = Game{who: new_world(), at: new_column(), speed: new_column(), fuse: new_column()}

id = create(edit g.who)
put(edit g.at, g.who, id, vec3(0, 10, 0))
put(edit g.speed, g.who, id, vec3(1, 0, 0))

update_with(edit g.at, g.speed, g.who, (at: Vec3, speed: Vec3) -> Vec3: add(at, scale(speed, dt)))

loop id in count_down(edit g.fuse, g.who, dt):
    _ = remove(edit g.who, id)
```

- **An id never means somebody else.** The place of a removed object is used again,
  but with another turn, so an old id finds nobody: `exists` is false and `part_or`
  answers with the other value. What a removed object had goes with it.
- **A column is a type of its own for each kind of data**, so a position cannot be put
  where a speed belongs. Types of only numbers lie packed, one after the other.
- **The answer is the same every time**, on one core, on all of them and on the web.
  A system gives an object its new part from what that object had, and nothing else.
- **Time can be turned back.** A world and its columns are values: `kept = g` keeps the
  moment, `g = kept` goes back to it, and the same steps from there give the same again.
- **An object can be under another**, as a wall under its house: `put_under`. Remove the
  house and its walls go too. Give each one its place in its parent, and `pass_down`
  works out the places in the world, however deep it goes:
  `pass_down(edit g.placed, g.at, g.who, add)`, or `Mat4` and `mat_times` when they turn.
- **Make and remove after a system, not in it**: `ids_where` and `count_down` answer
  who it is about, in the order of their places.

| | |
|---|---|
| who there is | `new_world` `create` `create_many` `make_room` `make_turns` `remove` `exists` `population` `ids` |
| who is under whom | `put_under` `leave_parent` `parent_or` `children` `pass_down` |
| what they have | `new_column` `put` `take_out` `has_part` `part_or` `maybe_part` |
| systems | `update` `update_with` `update_with_two` |
| who is it about | `ids_where` `count_down` `held_in` |

A system that needs more than two other columns is a loop over them:

```orion
loop parallel i in 0 until length(xs):
    if turns[i] is now[i]: xs[i] = ...
```

where `turns` is the column's and `now` the world's.
