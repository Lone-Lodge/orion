# outdoors

What a land in its weather is to one who goes on it: ice that bears, water to wade in, trunks to go round, and what is heard underfoot.

In a game of components, once in `before_start()`, and again when the weather has changed:

```orion
walk_on_land(land_outdoors(Outdoors{land: land, ice: year.ice, litter: year.litter, weathered: some(snow)}))
```

A game that steps its own [`adventure`](../../character/docs/adventure.md) says it before each step:

```orion
goes_on_land(edit a, edit felt, land_outdoors(o))
go_by(edit a, hands, dt)
loop s in steps_heard(edit soles, a, dt): loop on in heard_outdoors(o, s.at): ...      # `step_on(on, n, s.hard)` in thuds
```

- **Ice** bears somebody of eighty kilos when it is thick enough, which it is first where the water is shallow. When it melts one is in the water.
- **Underfoot** it is water, ice, snow, sand by the shore, stone on a road, in a steep slope and on what somebody has built, leaves under the trees in autumn, and
  otherwise grass. Who goes through a bush hears the leaves too.
- **Trunks** stop one, and bushes do not.

| | |
|---|---|
| the land | `Outdoors` `land_outdoors` |
| a place of it | `firm_outdoors` `wet_outdoors` `heard_outdoors` |

## What it does not do

- Make the land or its weather: they are [`terrain`](../../terrain/docs/terrain.md), [`seasons`](seasons.md) and [`weather`](weather.md).
- Bend the bushes: that is [`vista`](../../terrain/docs/vista.md) and [`woodland`](../../foliage/docs/woodland.md).
