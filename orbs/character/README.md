# character

Somebody of flesh and bone where the thing stands, who goes where the thing goes: on its feet, that stay where they are set down.

```
thing alva:
    at = (4, 0, 2)
    character = 1.7            # metres tall
    paint = (0.7, 0.3, 0.2)
    walk_speed = 1.6           # with `use path`: goes where `GoTo` says, or where its `mind` wants to
    mind = "villager"
```

`use character` is all in a game of components. Nobody says "walk" or "run": the figure takes its steps, its lean and its turns from how fast
its thing moves, whoever moves it: `path`, `mind` or a system that writes `at`. More than 14 metres a second is to be put there.
`at` is where its feet are.

The one who is steered is not one of these: that is `walks = true` in [`adventure`](../adventure).

A program with a `main` does it itself:

```orion
it = stands_at(1.8, at, turned)                          # once
it = goes_with(it, at, turned, ground, seconds)          # each step; then it.figure and it.feet into a `Crowd`
```
