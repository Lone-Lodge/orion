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
| `arena.or` | starts the game and names its nine plugs, from who is chosen to what is heard. Begin here |
| `match.or` | the field, who is on it, the waves, who falls and who wins |
| `heroes.or` | how each one strikes, the three abilities, and a hero led by hand or by itself |
| `heroes.rules` | how strong everybody is and what each ability does, for [`ability`](../../orbs/ability) |
| `scenes/arena.scene` | where towers and hearts stand on one side; the other is the same, turned |
| `drawing.or` `hearing.or` | what one sees, what one hears |
| `game.config` | the window and the sound |
| `Orbit.toml` | what it is called as an app, and that a phone holds it wide |

The figures are from the kit [`critters`](../../kits/critters).
