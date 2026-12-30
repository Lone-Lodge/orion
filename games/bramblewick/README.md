# Bramblewick

A castle on a crag in a misty lake, to build on by hand. It is also where new parts of the engine are tried: what they
do is seen here, in a whole game, and not on a page of its own.

Space opens the tools in a ring round the hand. A press on a thing opens a ring with what can be done with it.

**P walks from where the hand is**, on foot in the castle as it stands, and P goes back to building. What one does there is only so while one is there.
Grass lies down where one goes, snow and sand keep the prints for some minutes, bushes give way and rustle, and trees do not.
Each ground has its own steps: grass, sand, snow, leaves, stone and ice. A lake that has frozen thick enough is walked on, and where the ice is thin one falls in.
A hall with a door in it has a room, with a floor of boards, a table and lanterns that burn in the evening. The door opens for who comes and shuts behind them.

**What happens with a thing is chosen in its own ring**: a gatehouse, a house or a chest opens with a key, freely, or when somebody has been helped, anything gives something, and a tower is a
place to reach. "Words" writes what one reads there. Beside the thing stands what holds for it, and what cannot be meant, as a key that nobody gives. On foot, E uses what one stands beside.
A **Person** is put out with a press, and a way that is drawn is the round they go. They can want something, thank for it and say something, in the ring and under "Words".

**A person can keep guard**, chosen in the same ring: "Keeps watch" calls out and does not let one out of sight, "Gives chase" runs after one and puts one out where one came in, and
"Calls the others" brings them. They are not sure at once, lose one who hides (C crouches), look where they saw one last and go back. The white line on the ground is what a chosen guard sees.
On foot, V shows what all of them see, and what the one that one looks at knows and does. R has that one do it another way, at once and with all it remembers, and it stays so when one goes back to building.
What they want is text, `guards.minds` and `guards.rules`, for the orbs [`mind`](../../orbs/mind) and [`ability`](../../orbs/ability). `guarding.or` is how they go. They keep to the ground, and do not climb stairs or towers.

It is the orb [`story`](../../orbs/story), and `telling.or` is what the castle adds to it.

**Castles are given away and got** on the page "Mods" in the menu, the orb [`modmenu`](../../orbs/modmenu): the castle as it stands becomes a .zip for a friend, and
those of others are under "New". A castle is `castles/<name>.castle` in the mod. `castle_faults` and `sharing.or` say no to all that could not be built, whoever has made it.
What its maker has mixed or placed of sounds stays with the maker.

F1 opens the engine's editor in it. Every tower, wall, house and piece of land is a thing there (`edited.or` goes both ways), to be moved, sized,
copied and removed, and the castle's own tools lie in the editor's ring on Space. What is done in either is undone in either. The Library has towers, halls, walls
and houses to drag in. The blocks are not things yet:
those are pulled by hand.

```sh
../../dist/orbit.exe run bramblewick.or
```

What is heard of the land comes by itself (`heard.or`): water laps in a lake and runs in a river, the wind goes through each wood, birds sing there by day, each from its own tree, and crickets play there on summer evenings,
and it rings among the houses. How it is mixed stands in `sound.scene`. Mixer and Sound places in the editor change it and add to it, and that is kept with the castle.

Pictures without a window: `bramblewick still views` (day, dusk and night), `still rings` (the tools), `still castle`, `still walk`, `still yard` (the way up on foot), `still beach` (the shore, and a dive), `still wade` (out into the lake on foot, and with `dusk` in the evening), `still pulls` (all the handles of a thing),
`still rules` (a locked gate and its key), `still folk` (somebody with an errand), `still guards`, `still openings` (windows, doors, lamps, banners and colours), `still surfaces` (gold and polished stone), `still fires` (what burns before the gate, and with `fireworks` over the towers) and `still bed` (flowers).
`bramblewick count` says how long a pull takes.

The castle is the kit [`castle`](../../kits/castle), the houses are [`town`](../../kits/town), and all that is drawn by
hand goes through [`handwork`](../../orbs/handwork) and [`toolbelt`](../../orbs/toolbelt).

Small birds look for food in the yard, by the gate, in the garden and by the water. They fly up for who comes, and leave at night and in hard rain (the orb [`birds`](../../orbs/birds)).

## The page

```sh
../../dist/orbit.exe package bramblewick.or web --live
python3 page.py
```

writes `dist/page.html` (`--live` is what brings the editor along), one file with the title, the search text and the two hooks that a page on claude.ai needs: the
picture that is saved, and `data-meter`, by which it sends its numbers.
