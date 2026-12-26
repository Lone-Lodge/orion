# Rules that meet

A glade with wooden figures, a pond, hay and barrels, where fire, rain, lightning, frost and
wind meet. Fire spreads and rain puts it out, lightning jumps between those who are wet, who
is frozen shatters when hit, and barrels do what barrels do. None of that is in the program:
it stands in [`magic.rules`](magic.rules), and can be changed while it runs. It tries the orb
`ability` together with `motion`, `physics`, `vfx` and `render`.

```sh
orbit run examples/magic/magic.or              # a window: 1 to 7 choose, 8 asks why, F fights, Z goes back
orbit run examples/magic/magic.or -- count     # how long a step takes, and the sum of all there is
orbit web examples/magic/magic.or
mkdir -p mods; cp -r examples/magic/more/winter mods/   # run beside it, and it is winter
python3 -m http.server -d examples/magic 8099  # http://localhost:8099
```

## Mods

Every text in this folder can be changed from outside, and so can the hat. A mod is a folder or a .zip
with files of the same names that say only what differs; the orb [`mods`](../../orbs/mods) lays them over
the game's own. On the page, drop one anywhere, or press "Mods" and write your own. In a window, put
it in a folder `mods` where the game is started.

| | |
|---|---|
| `magic.look` | light, snow, colours, how many wear hats |
| `magic.rules` | what everything does |
| `magic.words` | the buttons, in English and Swedish |
| `magic.config` | the settings: how loud it is |
| `music.tune` `sounds.tune` | what is heard |
| `hat.glb` | a hat of one's own |

There are four in [`more`](more): winter, santas, storm, and one that is broken on purpose.

`follow_news` in `magic.or` makes what the rules tell of happen, and `let_fly` shows it.
The sum is the same in the page; `tools/wasm_conformance.sh` checks that.
