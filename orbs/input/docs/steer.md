# steer

What somebody wants to do in a game, whatever they hold: keys, mouse, pad or fingers.

## Try it without a window

Save this as `check.or` and run `orbit run check.or`.

```orion
use input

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
`shares_key(t, name)` names the actions that the same key does too, to warn of.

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
  [`window`](../../window/docs/window.md). One that has a word to show gets a round button for the thumb.
- **`steering.by`** is what was used last, `"keys"`, `"pad"` or `"fingers"`, to show the right hints.

Put `thumb_parts(g.steering, s)` in a `screen` of [`ui`](../../ui/docs/ui.md) for the thumb stick and the
buttons. They are only there when somebody uses their fingers. Hand `steered` the screen that
`rest_of` gives, and what is pressed in a menu does not steer.

The mouse turns the view while a button of it is down, and all the while when it is locked: call
`window_keep_mouse(true)` for each picture. A game made with [`engine`](../../engine/docs/engine.md) says `mouse = locked` instead. `mouse_turns`, `stick_turns` and
`up_is_down` are for the settings, and `ways` for the keys that go: "ahead", "back", "left",
"right" and "fast". An action with such a name is that way: `action("fast", [])` says that nobody runs, and Shift is free. `thumbs` is false where nobody goes anywhere, and then there is no thumb stick but in a mode with a locked mouse.
With `touch` false a finger is only a mouse, and in a game made with `engine` it is false until `game.config` says
`touch = true` under `steering`. [`settings`](../../ui/docs/settings.md) sets them all from a file.

**Two thumbs, as in a game of fights**: `action("strike", ["f"], "Strike", large: true)` first of them lies under the right thumb with the others in
a bow round it, and is done for as long as it is held. One with `aims: true` is pulled from its button and done when the finger is let go of:
`st.pulls` is its name meanwhile, `st.pull` the way, x to the right and y ahead, and nothing for a mere press. On the cross that comes up it is
called off, and `st.calls_off` says so. `tell_rests([Rest{name: "kick", left: 0.8, of: 1.2}])` shows on the button how long it rests. While a menu
or a talk takes the mouse, a game made with `engine` has neither stick nor buttons on the screen.

What one does for a while has actions of its own: `new_steering(all_actions(actions, [mode("driving", locked, [action("brake", ["space"])])]))`,
and `go_to_mode(edit steering, "driving", s)` when it begins. Then only those of that mode are heard, beside those that have none, and
a key of the mode is not that of another action too. An action that several modes have is one: give it the same keys in all of them, and a new key goes for them all. What is down when it changes has to be pressed again.

The player picks a key in a settings menu: wait for `key_just_used(s)` of [`grip`](grip.md), give
the menu a screen with no `events` meanwhile, and call `_ = give_key(edit g.steering, "jump", key)`. An
action that loses its only key gets the old one of the other, so none is without. `key_for` is what
to show, and `keys_chosen` what to keep, for `steering.keys` in `settings`.

| | |
|---|---|
| what one can do | `action` `new_steering` |
| what one does for a while, as driving | `Mode` `mode` `Mouse` `all_actions` `go_to_mode` `press_anew` |
| for each picture | `steered` `wants` |
| keys of one's own | `key_for` `give_key` `keys_chosen` |
| for fingers | `thumb_parts` `thumb_spot` |

## What it does not do

- Tell two players' pads apart: they are taken as one.
- Shake a pad: that is [`grip`](grip.md).
- Read a pad on a Mac outside a page.
