# mimic

Figures that move as somebody did in a recording. The rules in [`motion`](motion.md) say where a
figure goes. Ten times a second `mimic` finds the moment, in all the recordings it knows, that
is most like how the figure is held now and that goes on to where it is going. It goes on
from there. This is called motion matching.

```orion
habits = people_habits()                  # real people, or `learn` from recordings of your own
# `people_ahead()` in every picture before that learns them on another core
edit mimes = new_mimes()

# every step
walk(edit crowd, who, ground, dt)         # or lead, simulate and catch_up
mime(edit mimes, habits, crowd, who, ground, dt)

# every picture
edit all = skeletons(crowd, bodies, who)
mimed(edit all, mimes, crowd, who)        # then `bones`, or `puppet` for a model, as always
```

There are no states to draw up and no transitions to set: with more recordings, it moves in
more ways.

## Real people, ready to use

`people_habits()` is 101 recordings of real people, six minutes of them and twelve with the mirrored:
standing, walking, running, starting, stopping, turning, backwards and sideways. They lie in the
program as `people.moves`, one megabyte, and are learnt the first time somebody asks. Who is steered
in [`adventure`](../../character/docs/adventure.md) moves by them already. [`tools/people`](../../../tools/people) chooses, mends and packs them.

They come from Carnegie Mellon University, free for all use, games that are sold too. It asks
to be named, so put this where your game thanks people:

> The data used in this project was obtained from mocap.cs.cmu.edu. The database was created
> with funding from NSF EIA-0196217.

## What somebody does when told

`people_who_act()` knows the same, and 19 things that are done only when `mime_take` asks for them by `take_called`:

| | |
|---|---|
| `kneel` `pick up` `drink` | once, and `kneel` until told to rise |
| `greet 1` `greet 2` | with the arms only, so it walks on meanwhile |
| `wait 1` to `3`, `talk 1` to `3`, `listen 1`, `sell 1` `sell 2`, `knead` | standing, until told to stop |
| `sit 1` to `3` | down on a seat, there, and up again: the hips come to 0.62, 0.60 and 0.47 m |
| `carry` | walking with something in the arms |

`mime_ends` lets it rise and go on. `take_begins_at` says where to stand first, so that the hips come down on the very
seat. The easy way is `act` in [`adventure`](../../character/docs/adventure.md), which walks there by itself.

A `MoveRecording` of your own does so too when it has a name and is learnt by `learn_acts`: from pose `from` to `to` it goes
round for as long as it stays, and `arms: true` is for the arms alone.

## Recordings of your own

```orion
edit habits = new_habits(person(1.75))
why = learn(edit habits, recordings)      # a Glb with movements; "" when it went well
```

A `.glb` with movements, or a `.bvh` read by [`bvh`](../../models). Any size will do, and any names that
`puppet` finds arms and legs by. Everything is learnt mirrored too. What helps:

- walking and running at several speeds, straight on and in bends,
- starts, stops and turns, and somebody who stands,
- backwards and sideways, for who looks one way and goes another (`Figure.face`).

The floor is found by where the feet are. Recordings where nobody moves over the floor teach
only how one stands there. `Habits.fastest` is how fast it can go. One `Habits` for each way to
move: people, zombies, the old.

To choose among them first, `recordings_in` gives them as lists of poses to cut and mend, `learn_all`
learns those, and `packed` and `unpacked` keep them small in a file.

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
   The recording knows where a foot will land next, so the ground there is felt while it is still in the air: it goes over the
   edge of a stair, comes down with its whole sole on a step, and lies along a slope. Steps are as long as the speed
   asks for, and shorter up a hill. The body leans into the hill, and into a bend by how fast it runs.
4. **Weight.** What is heavy does not stop at once: the hips glide on over a jump between
   recordings.
5. **Rest.** Who has nowhere to go stands as [`motion`](motion.md) says, on feet that stay where they are: people in
   recordings shift and tramp. A small step for each foot takes it there, and it sets off again from where it stands.
6. **Posture.** Those who were filmed lean each their own way, and set off bent double. What is learnt
   leans as far as its speed asks for, a hand's breadth at a run, and keeps a little of its own.

It goes where the recording goes, drawn softly towards its `Figure`, and is never more than
about a fifth of its height from it. Who has fallen is left to `motion` until it stands.

The head goes before the feet: it looks where the figure is about to go, and `mime_looks` tells it to look somewhere else, as at
who talks or where the camera points. The breast follows a quarter of the way.

## How long it takes

With nine minutes to choose from (the mirrored ones too): 500 figures 11.6 ms a step on four
cores of a cloud machine, `walk` too. One alone takes 0.02 ms, and on real stairs, with a ray for each place it feels, some
tenths of a millisecond with all its physics. `looks_every = 0.2` makes the search half as dear.

## Left out

Four legs, hands that hold something, climbing as such, and what two do together.
