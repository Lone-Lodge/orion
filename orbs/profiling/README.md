# profiling

What is slow, what is wrong, and the line where to mend it.

```orion
type Wish: open_meter

loop did in ask(edit g.ui, s, screen([pinned(top_right, frame_meter(g.is_open, open_meter))])):
    choose did.what:
        open_meter then: g.is_open = not g.is_open
```

| | |
|---|---|
| [`devtools`](docs/devtools.md) | F12 in every program with a window |
| [`blame`](docs/blame.md) | the worst first, with file and line |
| [`cost`](docs/cost.md) | what each part takes of a picture |
| [`meter`](docs/meter.md) | how fast it goes, in a corner |
| [`flaws`](docs/flaws.md) | what flickers and trails, and why |
| [`fault`](docs/fault.md) | the last seconds before a game stopped, to play again |
