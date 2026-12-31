# input

What somebody wants to do, whatever they hold: keys, mouse, pad or fingers.

```orion
edit t = new_steering([action("jump", ["space"]), action("throw", ["g"])])
hands = steered(edit t, s)
if wants(hands, "jump"): jump()
shake(0.9, 0.3, 0.15)                                # felt in the pad
```

| | |
|---|---|
| [`input`](docs/input.md) | keys, mouse and pads as they are |
| [`steer`](docs/steer.md) | actions, sticks and keys that can be changed |
| [`grip`](docs/grip.md) | what the hands feel: shaking, light and triggers |
