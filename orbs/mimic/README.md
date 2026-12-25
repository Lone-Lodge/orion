# mimic

Figures that move as somebody did in a recording. The rules in [`motion`](../motion) say where a
figure goes. Ten times a second `mimic` finds the moment, in all the recordings it knows, that
is most like how the figure is held now and that goes on to where it is going. It goes on
from there. This is called motion matching.

```orion
edit habits = new_habits(person(1.75))
why = learn(edit habits, recordings)      # a Glb with movements; "" when it went well
edit mimes = new_mimes()

# every step
walk(edit crowd, who, ground, dt)         # or lead, simulate and catch_up
mime(edit mimes, habits, crowd, who, ground, dt)

# every picture
edit all = skeletons(crowd, bodies, who)
mimed(edit all, mimes, crowd, who)        # then `bones`, or `puppet` for a model, as always
```

There are no states to draw up and no transitions to set: with more recordings, it moves in
more ways. Try it in [`examples/mimes`](../../examples/mimes).

## Recordings

A `.glb` with movements, or a `.bvh` read by [`bvh`](../bvh). Any size will do, and any names that
`puppet` finds arms and legs by. Everything is learnt mirrored too. What helps:

- walking and running at several speeds, straight on and in bends,
- starts, stops and turns, and somebody who stands,
- backwards and sideways, for who looks one way and goes another (`Figure.face`).

The floor is found by where the feet are. Recordings where nobody moves over the floor teach
only how one stands there. `Habits.fastest` is how fast it can go. One `Habits` for each way to
move: people, zombies, the old.

`mime_take` does one recording from a moment to its end: a dance, a wave. `mime_shows` says which
recording somebody is in, and where.

## How it works

1. **Which moment.** A moment is 27 numbers: where the ankles are and how they and the hips move,
   where it will be in a third, two thirds and a whole second, and which way it will look. The
   nearest is taken, when it is clearly better than going on. Moments lie in boxes of 16, and a
   box whose side is too far off is passed by.
2. **No jump.** What differs when it goes over is kept beside the recording and fades out,
   half of it in a tenth of a second (`fades_in`).
3. **Feet that stand.** A foot that stands in the recording stands still in the world, as high as
   the ground is there. The leg bends to reach it, and the hips come down when it cannot.

It goes where the recording goes, drawn softly towards its `Figure`, and is never more than
about a fifth of its height from it. Who has fallen is left to `motion` until it stands.

## How long it takes

With nine minutes to choose from (the mirrored ones too): 500 figures 11.6 ms a step on four
cores of a cloud machine, `walk` too. `looks_every = 0.2` makes the search half as dear.

## Left out

Four legs, hands that hold something, stairs and climbing as such, and what two do together.
