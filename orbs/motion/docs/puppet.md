# puppet

Between models with recorded movements ([`glb`](../../models/docs/glb.md)) and figures that move by rules
([`motion`](motion.md)), both ways:

```orion
choose rig_of(soldier):
    ok(rig) then:
        # The soldier's run, on a figure with legs of another length.
        pose = pose_put(pose_from(rig, stance(soldier, "Run", s.time), person(1.8)), at, turned)
        # And the soldier walking by the rules, with feet that do not slide.
        actors_of(soldiers, [puppet(rig, f.build, pose_of(f, feet))])
    error(why) then print_line(why)
```

- **`rig_of` finds the bones by itself**, once for each model: by names as Mixamo, Blender, Unreal
  and many others write them (`LeftUpLeg`, `thigh.L`, `calf_l`, `leg_joint_L_2`), and by what hangs
  in what. It says what is missing. It also sees which way the model looks, and turns it.
- **`build_of`** is a `Build` with the lengths of the model. A figure that has it, `figure(build_of(rig), ..)`, reaches as far as the model does: its feet stand still and
  its hand comes to the very edge it takes, whatever the arms and legs are like.
- **`pose_from`** gives a `Pose` for somebody who stands at 0 and looks along z, and `pose_put` moves
  it. Mix it with what the rules say by `mix_pose`.
- **`puppet`** gives an `Actor` where the pose is, as large as its legs should be. So one model can
  also do what was recorded for another: `puppet(b, build, pose_from(a, .., build))`.
- **Fingers** bend as the pose says, by names as `index_01_l` or `LeftHandMiddle2`; the thumb stays with the hand.
- **What it knows nothing of**, as a tail or a cape, stays as it was made in what it hangs in.

| | |
|---|---|
| once for a model | `rig_of` `build_of` `body_nodes` |
| from a recording | `pose_from` `pose_put` |
| to a model | `puppet` |

## What it does not do

- Animals on four legs, and people without arms.
- Keep hands and feet where they were in a recording of somebody with arms and legs of another length: a foot
  that stood still there may slide a little on somebody else. By the rules it does not.
- It believes that the model was made standing up, with flat feet. Where its arms were does not matter.
