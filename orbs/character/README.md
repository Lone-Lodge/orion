# character

Somebody of flesh and bone where the thing stands, who goes where the thing goes: on its feet, that stay where they are set down.

```
thing alva:
    at = (4, 0, 2)
    character = 1.7            # metres tall
    paint = (0.7, 0.3, 0.2)
    walk_speed = 1.6           # with `use path`: goes where `GoTo` says, or where its `mind` wants to
    mind = "villager"
    ragdoll = 8                # when the thing is destroyed its body falls, and lies there so many seconds
```

`use character` is all in a game of components. Nobody says "walk" or "run": the figure takes its steps, its lean and its turns from how fast
its thing moves, whoever moves it: `path`, `mind` or a system that writes `at`. More than 14 metres a second is to be put there.
`at` is where its feet are.

`moves = "wave, idle"` is what it does over how it goes: a movement out of the folder `moves`, a `.glb`, a `.bvh` or a `.move`
that is written by hand or in the editor. Who stands does it with all of the body, and who walks only above the legs.
In the editor they are in the ring "Moves" of who is pointed at, and "wave" under "Bring in" gives the game a few to begin with.
`send(edit world, PlayMove{to: id, move: "wave"})` has it done once, and so has `move = "strike"` on an ability in the `.rules`.

A body that falls keeps the speed it had and meets what is `solid` within a few metres; on land of your own it lies as if that was flat there.
Nothing in the game stands on it or is stopped by it.

The one who is steered is not one of these: that is `walks = true` in [`adventure`](../adventure).

A program with a `main` does it itself:

```orion
it = stands_at(1.8, at, turned)                          # once
it = goes_with(it, at, turned, ground, seconds)          # each step; then it.figure and it.feet into a `Crowd`
falls_down(edit fallen, it, near, 8)                     # `near` is what is firm round it, as `fixed` bodies; then lies_on(edit fallen, seconds) each step
```
