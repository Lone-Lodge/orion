# window

One window: the same on Windows, Linux (X11), Mac, Android (`orbit package`) and in a page, where it is a canvas.
`orbit` links in what it needs by itself, so there is nothing to write in `Orbit.toml`.

Most programs draw with the orb [`gpu`](../../gpu/docs/gpu.md), whose `show` opens the window
and hands each turn a `Screen`. This is what one can ask it:

```orion
if held(s, "w"): forward()
if pressed(s, "space") or pressed(s, "mouse_left"): jump()
loop e in s.events:
    if e.what is "wheel": zoom(e.y)
    if e.what is "text": name = name + e.key
```

- `s.width` and `s.height` are pixels, `s.mouse_x` and `s.mouse_y` count from the upper
  left corner, and `s.scale` says how many pixels one of the designer's is.
- `s.time` is seconds since the start and `s.step` since the last turn, evened out while the pictures come evenly.
- Nothing is held when another window takes the keys over.

**Events**: `key_down` `key_up` `text` `mouse_down` `mouse_up` `mouse_move` `wheel`
`resize` `focus` `blur` `close` `command` `paste`, and
- `finger_down` `finger_move` `finger_up`, where `key` is which finger, for several at once.
  The first one is the mouse too. In pages, on Android and on Windows; elsewhere a finger is only the mouse.
- `stick`, where `key` is `left` or `right`, and x to the right and y up from -1 to 1: how far
  that stick of a pad is pushed. It comes when that changes.
- `look`, how the mouse was moved since, after `window_keep_mouse(true)`: it hides the mouse and
  keeps it there, for games where it turns the view. Say it for every picture; `window_mouse_is_kept()` is whether it is so now. It is
  free while another window is in front, and while something over the program needs it (`window_frees_mouse`). On Windows and in most
  pages it is the mouse's own counts, before the system makes them quicker or slower.
- `turn`, how a pad or a telephone was turned in the hand since, in radians to the right and up, after
  `window_tells_turning(true)`: for aiming. From a DualSense or DualShock, and a telephone's own sensor.

**The clipboard**: `copy_text(says)` puts a text there. When the person asks for what is there,
with ctrl and V (cmd on a Mac), it comes as the event `paste` with the text in `key`. Ctrl and
A, C or X come as `command`, with `key` "all", "copy" or "cut".

**The whole screen**: `window_fills_screen(true)` takes it, without a frame, and `false` goes back. With `alone: true` it has the screen to itself on Windows.
In a page it happens when somebody presses the next time, for a browser allows it only then.

**How often there is a turn**: as often as the screen shows a picture, and

- `window_displays()` are the screens on the desk, `window_display()` the one it stands on, and `window_to_display(1)` takes it to
  the second. `window_resizes(1920, 1080)` gives it another size, in the screen's pixels. A page and a telephone have none of these.
- `window_at_most(60)` no more than that, for what the player has chosen. 0 is as the screen again.
- `window_eases_to(30)` about so many while little happens, as in a menu. Each picture is there for as long as the one before it.
- Behind the window that is used it eases to 60 by itself. It is still smooth to look at, and the game that is played has the card.
- Minimised, or wholly covered by another window, it goes down to 15 within half a second. Time, sound and play over a net go on.
  `window_is_seen()` is false then, and what is only to be looked at need not be drawn: `no_picture()` in `gpu` leaves the window as it was.

`window_rests()` is true in the last three, and then how long a picture takes says nothing of the card. A page has no turns at all
while it is not seen. Measure with `ORION_AWAKE=1` where the window may lie behind others: then only `window_at_most` holds.

**Windows beside the first**, for tools, also on another screen. On Windows and Linux; a page, a telephone and so far a Mac have one
window, and `has_windows_beside()` says so.

```orion
choose window_beside("Library", 1400, 100, 420, 440):          # where on the screens, in pixels
    some(n) then beside = n                                    # draw in it with `show_beside_window(n, sheet)` in `gpu`
    none then beside = 0
if window_place(beside) is none: window_beside_ends(beside)    # somebody closed it
```

What is done in one comes in the same `Screen` as everything else, as if the window lay far to the right of the first: x is counted from
`window_place(n)`'s `from`. So there is one hand and one place to write, and what is held can go from one window to another, after `window_carries(true)`.

**A top of its own**: a program can draw the window's top row in place of the system's.

```orion
if window_own_top(76):                       # before the window opens, and for every picture
    top_button_at(x, 0, 46, 32)              # what is pressed there; the rest drags the window
    top_button_at(x + 46, 0, 46, 32, maximises: true)
...
window_does("maximise")                      # "minimise" "maximise" "close"
```

It is dragged, maximised by two quick presses, snapped and pulled at its edges as any window, and Windows
shows its places to snap to beside the button that `maximises`. On Windows and Linux. Elsewhere it answers
false and the frame stays. `window_is_maximised()` says which picture the button should have.

**A telephone's keyboard** comes up when a finger touches a place that was named with
`text_field_at(x, y, width, height)` for this picture, and what is written comes as `text`.
`text_is_written(false)` takes it away. The orb `ui` does both for its fields.

**Keys** are named after where they sit on an American keyboard, so W, A, S and D are under
the same fingers everywhere. What a key writes comes as `text`.

`a`-`z` `0`-`9` `f1`-`f12` `space` `enter` `escape` `tab` `backspace` `delete` `insert`
`left` `right` `up` `down` `home` `end` `page_up` `page_down` `shift` `control` `alt` `super`
`right_shift` `right_control` `right_alt` `caps_lock` `minus` `equals` `bracket_left`
`bracket_right` `backslash` `semicolon` `quote` `backquote` `comma` `period` `slash` `less`
`pad_0`-`pad_9` `pad_plus` `pad_minus` `pad_times` `pad_divide` `pad_enter` `pad_period`

**A pad's buttons** are keys too, so `held(s, "south")` works as `held(s, "w")` does. They are
named after where they sit, whatever is printed on them: `south` `east` `west` `north` `l1` `r1`
`l2` `r2` `back` `start` `l3` `r3` `dpad_up` `dpad_down` `dpad_left` `dpad_right`, and the left
stick as `stick_up` `stick_down` `stick_left` `stick_right`, and `touch_pad` pressed down. What they
feel, their light and their triggers are in [`grip`](../../input/docs/grip.md), which also says what works where.

`is_key("space")` says whether there is one of that name.

The mouse has `mouse_left` `mouse_right` `mouse_middle` `mouse_back` `mouse_forward`.

Without `gpu`: `window_open`, `window_loop(turn)`, `screen_now`, `window_title` and
`window_close`. The orb [`steer`](../../input/docs/steer.md) makes one thing of keys, mouse, pad and fingers.

The C is `runtime/pads.h`, `window_win.c`, `window_x11.c`, `window_mac.m`, and `orion_screen.js` for
pages. Proven by `tools/screen_test.sh`.
