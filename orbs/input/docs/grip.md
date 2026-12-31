# grip

What the hands feel, and what they hold. A game says once what is to be felt or lit, and each
thing does its best with it: a DualSense, a DualShock 4, an Xbox pad, another pad or a telephone.

```orion
shake(0.9, 0.3, 0.15)                       # the deep motor, the fine one, and how long
tick()                                      # a small tap, for a button on the screen
glow(vec3(1, 0.2, 0))                       # the light of the pad
push_back("r2", clicks(0.3, 0.6, 1))        # a trigger that gives way as that of a gun
push_back("l2", stiff(0.1, 0.7))            # a brake
```

- **Nothing has to be asked first.** What a pad cannot do it leaves, and where a trigger has no
  motor of its own the fine one shakes instead.
- **It goes to the hand that plays**: the pad used last, or the telephone when it was a finger.
  With the keys nothing shakes. `pad: 2` means one in particular.
- **Several shakes at once** are felt as the strongest of them, so a small one never stops a large.
- **Nothing is left on.** Shakes end by themselves, and behind another window, or when the program
  ends, all is still and the triggers are loose.
- `shaking_at_most(0.5)` is for the settings: not everybody wants to be shaken.

What is *pressed* comes as keys from [`window`](../../window/docs/window.md), and [`steer`](steer.md) makes one thing of pads,
keys and fingers. `window_tells_turning(true)` tells how a pad or a telephone is turned, for aiming.
For the rest there is `pad_held()`: sticks, triggers, fingers on the touch pad, how it is turned
and its battery. `pads_held()` gives them all, for several who play, and `player_lamps(2)` says on the pad
which one it is.

For hints and settings: `button_called("south", p.sort)` is "Cross" or "A", and
`key_just_used(s)` what somebody pressed when asked which key they want.

## What works where

| | Windows | Linux | Mac | page | Android |
|---|---|---|---|---|---|
| buttons and sticks | all of Xbox' kind, Sony | all the system knows | all the system knows | all the browser knows | all the system knows |
| shakes | yes | yes | yes | yes, but not in Firefox | yes, one motor |
| light, stiff triggers | DualSense; light also DualShock | the same, where one may open `/dev/hidraw*` | the same | when it is let through, see below | no |
| touch pad, turning | Sony | the same as light | Sony | the same as light; turning also the telephone | turning: the telephone |
| the telephone shakes | | | | Android, not iPhone | yes |

**In a page** a browser only lets a pad shake. Chrome and Edge can do the rest when `ask_for_pad()`
is called as somebody presses something: a box opens where one picks the pad, and the browser
remembers it. It answers false in other browsers, and where the page stands in a frame that does
not let it through (`allow="hid"`).

**On Linux** the light and the triggers need leave to open the pad as it is, which the rules that
come with Steam give.

**With Steam running** a pad may come as an Xbox pad, for Steam stands between: turn off Steam Input
for the game to have the light and the triggers.

The motors in the triggers of an Xbox pad shake in Chrome and Edge, not yet in a window. Pads that are
neither of Xbox' kind nor from Sony are not read on Windows.

## How it is done

`runtime/pads.h` knows how a pad from Sony writes its reports and takes them, and what is to be felt
at each moment; it is the same everywhere. The file that opens the window finds the pads and
talks to them, on a thread of its own on Windows and Linux, so no picture waits for a pad.
Proven byte for byte by `tools/pads_test.sh`, without a pad.
