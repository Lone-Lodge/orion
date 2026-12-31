# cutout

Figures in the plane, cut out in pieces that turn at their joints: one drawing for each piece, and moves that are
angles and not pictures. It is as soft at 240 pictures a second as at 60, and one move goes over in the next.

```orion
edit figure = orion_figure()                    # or: cutout_from(file, art)
add_cutout(edit sheet, edit figure, "orion")    # its pieces on a sheet of `flat`

edit acting = new_acting()
act_on(edit acting, figure, "run", step, pace: speed / 5)      # each step
choose acting.pose:
    some(pose) then sprites(data(cutout_sprites(figure, pose, feet, 1.45, faces: -1)))
    none then ...
```

The Orion figure has `idle`, `walk`, `run`, `jump`, `fall`, `land`, `crouch`, `dash`, `interact`, `hit` and `celebrate`, and for a runner that
can more `flip`, `kick`, `wall`, `dart`, `slide`, `duck`, `sneak`, `hang`, `climb` and `roll`. `flip` and `roll` are only drawn together: turn them round with `lean`.

## A figure of one's own

A figure is a text and a `.svg` for each piece, whose 0, 0 is the joint it turns about. [`orion.cutout`](orion/orion.cutout) is an example:
`bones` from the back to the front with what each hangs on, `soles` that may touch the ground, and `moves` with a pose for
each key. `planted` keeps the lowest sole on the ground, whatever the legs do. Hand it over with `cutout_from`, which says what is wrong
with it if something is.

A key comes when `at` says, from 0 to 1, and without it they are spread evenly. `mixes` gives a move something of another:
`(move: "run", with: "wave", from: "near_upper_arm", much: 1)`. [`poser`](../../editor/docs/poser.md) makes both by hand, in the picture.

`pulled_pose` is a pose with a hand or a foot pulled somewhere, and the limb that follows. `figure_with` is the figure with moves that are said elsewhere, as in a scene.

| | |
|---|---|
| a figure | `Cutout` `cutout_from` `orion_figure` `add_cutout` and in the file `CutoutFile` `CutoutBone` `CutoutSole` `CutoutKeys` `CutoutMix` |
| how it stands | `CutoutPose` `pose_in` `mixed_poses` `sole_under` `stood_pose` |
| its moves | `keys_of` `key_of` `shares_of` `with_moves` `figure_with` |
| by hand | `pulled_pose` `bones_under` `CutoutJoint` `cutout_joints` `bone_tip` |
| what it does | `CutoutActing` `new_acting` `act_on` |
| to draw | `cutout_sprites`, for a layer of [`flat`](flat.md) |
