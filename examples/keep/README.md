# The keep

Five watchmen and two servants in a walled yard at dusk, three chests, and you. They look and
listen, call to each other, go round to meet you from the other side, and search the corners
where they lost you. Nothing in `keep.or` says how: what they care about is in `keep.minds`,
one page of text for [`mind`](../../orbs/mind), and what one can do to another is in
`keep.rules`, for [`ability`](../../orbs/ability). [`path`](../../orbs/path) takes them there.

```sh
orbit run examples/keep/keep.or                # in a window
orbit run examples/keep/keep.or -- count       # how long a step takes, and the sum of all places
orbit web examples/keep/keep.or
python3 -m http.server -d examples/keep 8099   # http://localhost:8099
```

| | keys and mouse | pad | fingers |
|---|---|---|---|
| go | W A S D, shift to run | left stick | left thumb |
| look | drag | right stick | right thumb |
| see what they think | T | north | the button |
| see it from above | V | left shoulder | the button |

With their thoughts on, a red ring is where one of them believes that you are, right or
wrong, a yellow ring is the spot it has picked to stand in, and a line leads there. From above, a white
ring is one of them. Over their heads yellow grows as they get surer, red is somebody who knows, and blue has heard something.

Try to change `keep.minds`: give `catch` 4 in `tasks` and none goes round, take away `search`
and they go home at once, or raise `takes` for watchmen who are half asleep.

Who is steered moves by recordings of real people: the data was obtained from mocap.cs.cmu.edu, and the
database was created with funding from NSF EIA-0196217.
