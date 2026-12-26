# The tower

A ruin and a mannequin that you steer. It runs, jumps, climbs, rides the lift, and
carries and throws what is loose. Eight lanterns hang where one has to do all of that.
[`hero`](../../orbs/hero) moves it, [`steer`](../../orbs/steer) reads keys, mouse, pad and
fingers, and `tower.or` has the ruin, the camera and the menus.

```sh
orbit run examples/tower/tower.or                # in a window
orbit run examples/tower/tower.or -- count       # how long a step takes, and the sum of all places
orbit web examples/tower/tower.or
python3 -m http.server -d examples/tower 8099    # http://localhost:8099
```

| | keys and mouse | pad | fingers |
|---|---|---|---|
| go | W A S D, shift to run | left stick | left thumb |
| look | drag | right stick | right thumb |
| jump, and climb a wall | space | south | Jump |
| take, put down, let go of a wall | E | west | Take |
| throw | F | right trigger | Throw |
| see with its eyes | C | north | |

The sum is the same in the page: every bone and every crate is in the same place.
`tools/wasm_conformance.sh` checks that.

Who is steered moves by recordings of real people: the data was obtained from mocap.cs.cmu.edu, and the
database was created with funding from NSF EIA-0196217.
