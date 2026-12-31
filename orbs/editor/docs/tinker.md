# tinker

What a hand does when it builds is heard, through [`sound`](../../sound/docs/sound.md): a knock for each
piece, a soft thud when something is set down, a rumble while land rises, a stroke for the brush and air
when one looks about.

```orion
edit t = new_tinker()

# each turn
hear_craft(edit t, hand.craft, "pull")            # all that a hand of `craft` does
looks_about(edit t, eye, ahead)                   # the camera
listen_from(edit ears, eye, right)
hear_tinker(edit t, edit ears, seconds)           # before `speak`

# when something happens that `craft` does not know of
taps(edit t, "tiles", at, 60, 0.4)                # a roof is laid in 0.4 seconds
taps(edit t, "stone", at, 30, 0.2, back: true)    # a wall is taken away again
tap(edit t, "joined", some(at))                   # it met something and holds on to it
tap(edit t, "done", some(at))                     # a thing is finished
tap(edit t, "chosen")                             # a button: without a place
stroking(edit t, "leafing", 1, some(at))          # told each turn, as long as it goes on
```

- **`hear_craft`** says by itself `over`, `taken`, `joined` (what `Snap` of `craft` caught), `set`, `undone`
  and `redone`, and lets the stroke follow the hand. Its last word is what the pen does: "pull", "brush",
  "leafing", "land", "flow" or "" for nothing. What a game joins in its own way it says itself, with `joined`.
- **Many at once are not a noise.** The same sound comes again after 45 ms at the soonest. `taps` lays as many
  as can be told apart, uneven as by hand, a little higher for each, and heavier when each stands for more.
- **From far off too.** Who builds looks on from tens of metres away, so 4 metres are heard as 1 and 36 as 3,
  from the same side.
- **`set_loud(edit ears, 0.5, "hand")`** turns all of it up and down.

## The sounds

| | |
|---|---|
| pieces | `stone` `wood` `tiles` `metal` `glass` `earth` `leaves` `cloth` `water`, and every name that `material_of` knows |
| the hand | `over` `chosen` `taken` `joined` `set` `done` `undone` `redone` `refused` |
| as long as it goes on | `brush` `leafing` `land` `flow` `pull` `air` |

They are written in [`hand.tune`](hand.tune), a text of [`tune`](../../sound/docs/tune.md). A game changes a line, or
adds a sound of its own to be used by its name:

```orion
choose change_tune(tinker_tune, "lift", "vary(0.8, 1.2)"):
    ok(words) then t = new_tinker(words)
    error(why) then print_line(why)
new_tinker("{tinker_tune}\nsound bell: ring(noise(1) * swell(0, 0.002), 880, 2) * 0.1\n")
```

A text that is wrong is told in the log with its line, and the hand sounds as it always did. So is a
name that has no sound, once.

How long and how deep each is, and how strong beside the others, was measured in a film of a building game
that feels right: knocks at 400 to 1100 swings a second that are over in 40 ms, thuds at 70 and 164 that
are heard for half a second. Nothing is recorded.
