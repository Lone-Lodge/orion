# steer

What somebody wants to do in a game, whatever they hold: keys, mouse, pad or fingers.

## Try it without a window

Save this as `check.or` and run `orbit run check.or`.

```orion
use steer

define main() -> number:
    edit t = new_steering([action("jump", ["f"]), action("throw", ["g"])])
    require give_key(edit t, "jump", "g") is "throw"
    require key_for(t, "throw") is "f"
    0
```

Two actions declared with the same key both fire. Use `give_key` to reassign a key.

The return value names the action that gave up the key. An empty string means
no other action moved. Check `key_for` afterwards if a swap might be impossible.
An unknown action, an empty key or a swap that would leave another action
without any binding leaves the controls unchanged.

## In a game

```orion
steering = new_steering([
    action("jump", ["space", "south"], "Jump"),
    action("throw", ["f", "r2"], "Throw"),
    action("pause", ["escape", "start"])
])

st = steered(edit g.steering, rest_of(g.ui, s))
walk(st.go)
turn_view(st.look)
if wants(st, "jump"): jump()
```

- **`go`** is from W A S D, the arrows, the left stick or the left thumb: x to the right, y
  ahead, and at most 1 long. A stick that is pushed half way gives half.
- **`look`** is how much to turn the view since the last picture, in radians: from the mouse,
  the right stick or a finger on the right half. After `window_tells_turning(true)` also from
  how a DualSense or a telephone is turned in the hand, which is how one aims best with those.
- **`fast`** when shift is held, or a stick is pushed all the way.
- **An action is wanted as long as its key is down.** The keys are named as in
  [`window`](../window). One that has a word to show gets a round button for the thumb.
- **`steering.by`** is what was used last, `"keys"`, `"pad"` or `"fingers"`, to show the right hints.

Put `thumb_parts(g.steering, s)` in a `screen` of [`ui`](../ui) for the thumb stick and the
buttons. They are only there when somebody uses their fingers. Hand `steered` the screen that
`rest_of` gives, and what is pressed in a menu does not steer.

The mouse turns the view while a button of it is down. For a game that keeps the mouse, call
`window_keep_mouse(true)` and set `needs_press` to false. `mouse_turns`, `stick_turns` and
`up_is_down` are for the settings, and `ways` for the keys that go: "ahead", "back", "left",
"right" and "fast". [`settings`](../settings) sets them all from a file.

The player picks a key in a settings menu: wait for `key_just_used(s)` of [`grip`](../grip), give
the menu a screen with no `events` meanwhile, and call `_ = give_key(edit g.steering, "jump", key)`. An
action that loses its only key gets the old one of the other, so none is without. `key_for` is what
to show, and `keys_chosen` what to keep, for `steering.keys` in `settings`.

| | |
|---|---|
| what one can do | `action` `new_steering` |
| for each picture | `steered` `wants` |
| keys of one's own | `key_for` `give_key` `keys_chosen` |
| for fingers | `thumb_parts` `thumb_spot` |

## What it does not do

- Tell two players' pads apart: they are taken as one.
- Shake a pad: that is [`grip`](../grip).
- Read a pad on a Mac outside a page.

## Windowless example

`give_key` returns the action that lost the key, or an empty string. An unknown
action leaves the bindings unchanged. A swap uses a key of the same kind. If the other action would lose its only key and
there is no key of that kind to trade, the bindings stay unchanged.

<!-- game-parts-example -->

```orion
use steer

define main() -> number:
    edit steering = new_steering([action("jump", ["space"]), action("throw", ["f"])])
    print_line(give_key(edit steering, "jump", "f"))
    print_line(key_for(steering, "throw"))
    0
```
