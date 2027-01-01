# Orion Tech Demo

Darkwood: an old wood with deer and wolves, a battle of 325 in a glade, and a town at dusk: the world the engine is tried on, with as much in the
picture as the large games of today have.

```sh
orbit run                                        # in a window
orbit run -- still 1280 720 build/seen_ film4    # a picture: film1 to film7, ride1 to ride7, warden1 to warden5, magic1 to magic5
orbit run walks.or                               # over every open place of both towns, on foot and riding: is one stopped by nothing?
orbit package darkwood.or windows                # one .exe
```

**One rides as one wants**: W A S D and the mouse, and Shift gallops. The horse
goes round trees by itself, leaps trunks and fences when it is in haste, and follows the path at a gallop; Space asks for a leap. **The hours go by**, twelve minutes each by day and half that at night, and 7 goes straight to a robbers' fire in the night.
**9 goes to the hall of the kings**: a ruin with three seated kings twenty metres high above the path, and a stair up to it.

**Beside the town lies another**, of logs on high walls along a river, still in its winter: ride round the lake from the gate.

**X gets off the horse and on again**, from either side, standing or in a run: who gets off in a trot runs on. Far from it X whistles, and it comes. On foot one is the warden, with a sword and five spells. How he fights is [`warden.style`](warden.style), read by
[`swordplay`](../../orbs/combat), and what his spells look like is `warden.effects`. Ward is a shield of fire (`firewall.or`): it burns low, and flares up where it is struck.

**One fights from the saddle too**, with the same keys: a blow goes to the side somebody is on, stays lifted until the horse has come up to them, and does the more the
faster it goes. Who stands before a gallop is ridden down. The horse is frightened by blows and rears in the end, and who is struck hard, or while it rears, is
thrown off. `warden_fights_mounted` in [`warden.or`](warden.or) has it, and the blows called `saddle` in `warden.style`.

| Key | Pad | |
| --- | --- | --- |
| Left button | X | strike. Four follow on each other, and whoever asks for the next just as the one before is done strikes harder each time |
| Left button, held | X held, Y | a heavy one, held back as long as the button is down; no guard stands against it |
| Right button | LB | guard; raised just as a blow comes it turns it back, and the next strike is an answer |
| Space | A | roll the way one goes, a step aside where one stands still or keeps an eye on one (twice is a roll), or up where nobody is near; a strike on the way up out of it is a sharp one |
| X | left | up on the horse, or whistle for it; a step of one's own, or X again, and he lets it be |
| H | down | draw the sword, or put it away in the scabbard; it comes out by itself when somebody is near |
| Q, held | LT | the ring of spells: rime, ember, thunder, tremor and ward. Time nearly stands, and letting go chooses |
| R | RT | do the spell that is chosen |
| V | right | drink out of a flask; there are three, and the saddlebag fills them |
| Tab | R3 | keep an eye on one |
| F | L3 | look at what lies there, and talk |
| I, K, J, M | View | the bag, what the warden has learnt, the journal and the map; Q and E turn the page |

The warden is a man in black plate with his helm shut. His harness is [Knight (Final)](https://sketchfab.com/3d-models/6234171380f14c77b3d89efe973e9fab) by Daniel Grynningstjerna and his sword
[Bastard Sword](https://sketchfab.com/3d-models/0bb3279d41d248d59ec62bad4b6d3104) by avhatar, both [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and changed here. His mantle is strands of [`hair`](../../orbs/people), and his voice is worked out by [`voice`](../../orbs/sound).

**Whom one meets.** Every foe lifts its arm and flares up a quarter of a second before the blow falls: turn it back then, or go aside. Robbers wait at two
fires by the path and meet light blows with their own blade, a brute gives way for heavy ones only, and wolves go round one, leap, and run when half of
them have fallen. In a small glade off the path stand those who wear the skulls of beasts: one swings a whole tree and gives way for hardly anything, and three thin
ones run round one and strike from the side. By the path farther up three travellers rest at a fire ([`resting.or`](resting.or)), and on the square of the town there is one to go close to ([`townsman.or`](townsman.or)). In the glade two hosts stand before each other; the battle comes in three waves, the king with the last, and when he falls it is won.
In another glade, on the other side of the path, hangs a giant of red threads: it falls when its three knots are cut.

**What there is to do.** Runa stands by the stairs in the square, and her son has not come down from the bell in the wood. Talk to her with F: the journal, the
corner and the map tell where to go. It is written in [`darkwood.quests`](darkwood.quests) and [`darkwood.talks`](darkwood.talks), and ends in two ways. What the warden can learn
is [`darkwood.talents`](darkwood.talents), and what he can carry [`darkwood.goods`](darkwood.goods).

**The map is the world itself** ([`chart.or`](chart.or), by the orb [`world_map`](../../orbs/terrain)): a drawn sheet from afar, and a small model when one scrolls nearer. Pull it, turn it with the right
button, and press a place one has found to travel there, but not out of a fight. The round one in the corner is the same map, turned as one looks.

**Who falls carries something**: F searches the fallen, and picks the bitterroot that stands pale beside the road. In the bag one eats, drinks, sharpens the blade, and makes draughts and
black oil out of what one has found; what works on one is seen at the left edge with its time. Halla at the first stall in the east of the square buys and sells, and on the board where the street comes
into the square hang three contracts, the last of them the battle itself. What one told Runa has something come of it: one of two quests more.

**The game goes on where one left it**, with the bag, the quests and those who had fallen. "New" in the menu begins another beside it.

**What one hears.** Each place has an air of its own, and one goes softly over into the next: the sough of the firs and small birds in the wood, open wind
on the look-out, wind and crows over the snow, and many voices in the market. They are boxes in [`start.scene`](scenes/start.scene), and so is the mix: F1 in the game shows both. What moves and
what happens is in [`heard.or`](heard.or): the horse and its harness, wolves that howl far off, owls and crows, the battle, the smith, and a band in the inn. The music
([`darkwood.tune`](darkwood.tune)) is calm, tells of danger, and rises when there are blows near.

With `Travel by keys` on, under Settings and Gameplay, 1 to 5 and 8 go to a place at once and **6 shows the film**, 80 seconds along the same way each time, so that one version of the engine can be held against another.

The world is the kit [`wildwood`](../../kits/wildwood). It takes a strong card.

The iron in `iron.ogg` is recorded, all CC0 and by way of the collection FSD50K, and `tools/calls.py` cuts it:

| | recording | by |
|---|---|---|
| `anvil` | freesound.org/s/386105, freesound.org/s/386106, freesound.org/s/386100 | ldezem |
| `swords` | freesound.org/s/326782, freesound.org/s/326795, freesound.org/s/326800, freesound.org/s/326838, freesound.org/s/326841, freesound.org/s/326848, freesound.org/s/326850, freesound.org/s/326851 | JohnBuhr |
| `harness` | freesound.org/s/127555 | romulofs |
| `bell` | freesound.org/s/219047 | JarredGibb |
