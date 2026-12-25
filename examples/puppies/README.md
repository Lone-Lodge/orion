# Puppies

A puppy that knows nothing, in a glade with bones, berries, mushrooms and thistles. It finds
out by tasting, and listens to who praises and scolds. The page draws the small neural net in
its head while it learns, with what it believes about each thing, also those it never met. One
puppy can teach eleven others, and the brains can be saved. It tries the orb `brain` together
with `mind`, `ability`, `motion` and `render`.

```sh
orbit run examples/puppies/puppies.or              # a window: 1 praises, 2 scolds, 3 picks what a press lays out
orbit run examples/puppies/puppies.or -- count     # how long a step takes, and the sum of all there is
orbit web examples/puppies/puppies.or
python3 -m http.server -d examples/puppies 8099    # http://localhost:8099
```

What comes of what stands in [`glade.rules`](glade.rules), and no puppy gets to read it. The
sum, every weight included, is the same in the page; `tools/wasm_conformance.sh` checks that.
