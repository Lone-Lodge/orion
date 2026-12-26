# In the saddle

A painted wooden horse in the snow, and somebody to ride it. Five jumps stand in a ring. Pull
up the rails until the horse no longer dares, and the rider comes off over its ears. Every
hoof leaves its print where it stood. [`ride`](../../orbs/ride) moves the horse and who sits on
it, [`hero`](../../orbs/hero) the same figure on foot, and `saddle.or` has the yard.

```sh
orbit run examples/saddle/saddle.or                # in a window
orbit web examples/saddle/saddle.or
python3 -m http.server -d examples/saddle 8099     # http://localhost:8099
```

| | keys and mouse | pad | fingers |
|---|---|---|---|
| ride | W A S D | left stick | left thumb |
| gallop | shift | stick all the way | thumb all the way |
| walk | Q | stick halfway | thumb halfway |
| look | drag | right stick | right thumb |
| jump, though it does so by itself | space | south | Jump |
| get off, or call the horse and get on | E | west | Off, On |

`horse.py` makes `horse.glb`, with its skeleton and its painting, from nothing but numbers.

Who is steered moves by recordings of real people: the data was obtained from mocap.cs.cmu.edu, and the
database was created with funding from NSF EIA-0196217.
