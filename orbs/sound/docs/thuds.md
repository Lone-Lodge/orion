# thuds

Footsteps and blows as they were recorded: 103 of them, several of each, so that no two in a row are the same. 180 kB in the program.

```orion
steps += 1
_ = play_at(edit ears, step_on("grass", steps), at, 0.5, "steps")
_ = play_at(edit ears, hit_on("wood", blows, 2), at, 1, "things")
```

| | |
|---|---|
| `step_on(on, turn, hard)` | a foot on `grass` `stone` `wood` `snow` `carpet` `metal`, and on `gravel` `sand` `leaves` `mud` with what lies loose there |
| `hit_on(on, turn, hard)` | something struck: `wood` `metal` `glass` `stone` `earth` `flesh` |
| `hoof_on(on, turn, hard)` | a shod hoof: a knock on stone, a thud on earth and grass |
| `splash_on(turn, hard)` | water that something goes into: 0.3 a foot, 1 a body, 2 a fall from high up |
| `thuds_ahead()` | unpacks them all on another core, before the first step makes a picture late |

`turn` counts them, so that the next is another one, at a pitch of its own. `hard` is 0.3 for somebody who steals along or a tap, 1 for a
walk or a good knock, and 2 for a run, a landing or a blow that breaks things. What a name does not say is stone, as in `material_of`.

Whoever walks with [`adventure`](../../character/docs/adventure.md) is heard with these by itself, and so is who runs in the plane of
[`arches`](../../../kits/arches/README.md).

The recordings are Impact Sounds by Kenney (kenney.nl), CC0 1.0: free for anything. `tools/thuds.py` packs them.
