# threaded

Physics on a thread of its own.

`simulate` is done before the next line, so the picture waits for it. With many bodies that is what the picture has
least time for. `physics_thread` has the bodies on a thread of their own: a step is worked out on the cores that are free while the
picture is drawn, and the game has where everything is one step later.

```orion
edit p = physics_thread(vec3(0, -9.81, 0))
floor = put_body(edit p, fixed(box(vec3(50, 1, 50)), vec3(0, -0.5, 0)))
id = put_body(edit p, Body{..body(ball(0.5), vec3(0, 10, 0)), bounce: 0.5})

step_physics(edit p, 1 / 60)       # once a step of the game
body_at(p, id).at
```

| | |
|---|---|
| `put_body` `remove_body` | who is there from the next step on |
| `change_body(edit p, id, (edit b: Body): b.speed = up)` | a push, another place |
| `change_physics(edit p, (edit w: PhysicsWorld): ..)` | all the rest: joints, hulls, ground, gravity |
| `step_physics(edit p, seconds, finer: 2)` | begins a step and takes in the one before; `finer` does it in so many smaller ones |
| `body_at(p, id, part)` | place, turn and speed, also in between two steps |
| `ask_physics(p, question, given)` | a ray or who is near, answered in a later step by `brought` |
| `p.met` `p.took` | who met, and the milliseconds it took the thread |

1,728 boxes in a heap, on four cores with a picture that takes 16 ms of its own: `simulate` holds the picture up for 7.5 ms, and `step_physics` for 0.06.
8,000 boxes take 30 to 40 ms a step there, more than there is between two pictures, so there the picture waits all the same.

- **The answer is that of `simulate`**, to the last bit, one step later. The same calls give the same every time.
- **It is waited for when it is late**, natively. A step that takes longer than there is between two of them holds up the picture for the rest of it.
  A page cannot wait: there the bodies come some steps later when that happens, and go the same way.
- **What somebody has in the hand, or stands on, belongs in `simulate`**: that one answers in the same step, and few bodies cost little.
- **It cannot be kept and gone back to**: a copy of it has the same bodies. A game that is saved or rewound has its bodies in `simulate`.
