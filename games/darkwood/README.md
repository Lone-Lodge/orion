# Darkwood

An old wood with deer and wolves, a battle of 325 in a glade, and a town at dusk: the world the engine is tried on, with as much in the
picture as the large games of today have.

```sh
orbit run                                        # in a window
orbit run -- still 1280 720 build/seen_ film4    # a picture: film1 to film7, ride1 to ride4, warden1, warden2
orbit package darkwood.or windows                # one .exe
```

**One rides as one wants**: W A S D and the mouse, Shift gallops, and 1 to 4 go to the wood, the deer, the battle and the town. The horse
goes round trees by itself. It is evening when one comes down to the town.

**X gets off the horse and on again**: it stands where it was left. 5 is on foot by the battle. On foot one is the warden, with a sword and three spells. How he fights is [`warden.style`](warden.style), read by
[`swordplay`](../../orbs/swordplay), and what his spells look like is `warden.effects`.

| Key | Pad | |
| --- | --- | --- |
| Left button, E | X, Y | strike, strike hard: they follow on each other |
| Right button | LB | guard; raised just as a blow comes it turns it back, and the next strike is an answer |
| Space | A | leap aside, or up where nobody is near |
| Q, R, C | LT, RT, RB | rime slows all before him, thunder leaps from one to the next, tremor throws off their feet all who stand round him |
| Tab | R3 | keep an eye on one |
| 1 | up | ride |

The warden's face is made up, by [`face`](../../orbs/face), and his hair and fur are strands of [`hair`](../../orbs/hair). The licences beside
`face` (ICT-FaceKit, the skin and the recorded moves) must follow the game.

**F shows the film**, 80 seconds along the same way each time, so that one version of the engine can be held against another.

The world is the kit [`wildwood`](../../kits/wildwood). It takes a strong card.
