# scaffold

What [`rules`](rules.md) have built goes up before one's eyes, piece by piece, and is taken down the same way. Nothing
snaps into place.

```orion
edit s = new_scaffold()
# Each time that something has been built again:
build_up(edit s, built)
# For each picture:
follow_scaffold(edit s, dt)
loop f in forms: draw(resting(s, f) + going(s, f))
```

- **A wall comes along the line that was drawn**, from where the hand began, and grows from the ground up. A house comes
  from the ground up all round. Each piece falls the last bit, askew, and settles.
- **It is quick.** The longest wall takes a second, a hut less than half of that, so nobody waits for it.
- **What stood there stands still.** A piece that has one like it nearly in its place is that piece.
- **What a hand pulls is whole in every picture.** A line that is another again within a quarter of a second is in a hand:
  nothing of it falls. The walls of a house stand at once and its roof is laid row by row, a wall goes up behind the hand,
  low at the hand and high where it began, and what is moved is moved in one piece.
- **Undo and redo look the same**, because they are only another thing that is built: `build_up` is told what stands now,
  and the wall is taken down from its end, or laid again.
- **What is there from the beginning stands there at once**, and so does another whole place.

`resting` is the same list until `Scaffold.stamp` is another number, so it can lie on the card. `going` is told anew for
each picture.

| | |
|---|---|
| when it is built again | `Scaffold` `new_scaffold` `build_up` |
| each picture | `follow_scaffold` `resting` `going` `is_at_rest` |
