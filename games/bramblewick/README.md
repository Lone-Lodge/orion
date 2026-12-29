# Bramblewick

A castle on a crag in a misty lake, to build on by hand. It is also where new parts of the engine are tried: what they
do is seen here, in a whole game, and not on a page of its own.

Space opens the tools in a ring round the hand. A press on a thing opens a ring with what can be done with it.

```sh
../../dist/orbit.exe run bramblewick.or
```

Pictures without a window: `bramblewick still views` (day, dusk and night), `still rings` (the tools), `still castle`.
`bramblewick count` says how long a pull takes.

The castle is the kit [`castle`](../../kits/castle), the houses are [`town`](../../kits/town), and all that is drawn by
hand goes through [`handwork`](../../orbs/handwork) and [`toolbelt`](../../orbs/toolbelt).

## The page

```sh
../../dist/orbit.exe package bramblewick.or web
python3 page.py
```

writes `dist/page.html`, one file with the title, the search text and the two hooks that a page on claude.ai needs: the
picture that is saved, and `data-meter`, by which it sends its numbers.
