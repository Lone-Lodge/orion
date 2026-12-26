# The arena

A small whole match seen from above, on [`engine`](../../orbs/engine): one lane, two heroes, waves of small fighters,
two towers and a heart of crystal on each side. Whoever breaks the other's heart wins, after five to eight minutes.
It is meant to be copied: change it into a game of your own.

```sh
orbit run examples/arena/arena.or                 # in a window
orbit run examples/arena/arena.or -- count        # plays two matches by itself, and how long a step takes
orbit package examples/arena/arena.or android     # an app for a phone
```

| | keys and mouse | pad | fingers |
|---|---|---|---|
| go | W A S D | left stick | left thumb |
| strike what is near | J | south | the button |
| the three abilities | Q E R | west north east | the buttons |

Grim the badger takes much and strikes near. Rask the fox shoots far and breaks easily. A tower is safe until
the one before it has fallen. The small ones and the hero left over play by themselves.

| | |
|---|---|
| `arena.rules` | how strong everybody is and what each ability does, for [`ability`](../../orbs/ability) |
| `arena.scene` | where towers and hearts stand on one side; the other is the same, turned |
| `arena.config` | the window and the sound |
| `Orbit.toml` | what it is called as an app, and that a phone holds it wide |
| `arena.or` | nine plugs, from who is chosen to what is heard |

The figures are from the kit [`critters`](../../kits/critters).
