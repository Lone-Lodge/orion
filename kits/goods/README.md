# goods

Barrels, crates, firewood, benches, sacks, a ladder, and pots and tubs with flowers. They are made of the parts of
[`rules`](../../orbs/building), so what is built has them as it has its windows, in the same weather and drawn the same way.
[`dress`](../../orbs/building) puts them where somebody would have.

```orion
use building
use goods

placed = dressed(setting, goods(), goods_rules("lived in"), 0.8, 1)
loop p in placed: parts = parts + goods_parts(p, ground(p.foot))
```

| | |
|---|---|
| `goods` | the things and how much room each takes, for `dress` |
| `goods_rules` | what stands where, for one of `goods_looks`: "lived in", "flowers", "work" or "bare", which is nothing at all |
| `goods_parts` | one of them in its place, as finished parts of the kind "goods". What shines in a lantern is a "lamp" |

A house of [`town`](../town) has them by its walls and doors. It is a kit: `use goods` brings it in, and it never comes by itself.
