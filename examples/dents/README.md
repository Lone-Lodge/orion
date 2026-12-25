# Soft things

A yard where everything gives: cubes of jelly one sees through, a ball that flattens, a lump of
clay, six drums, a car with a front that crumples, and mud that keeps the tracks. Pull, hit,
throw, drive, and turn time back. `soft` moves all that is soft and the mud, `physics` the
car, its wheels and the crates, and `render` draws it.

```sh
orbit run examples/dents/dents.or                # in a window
orbit run examples/dents/dents.or -- count       # how long a step takes, and the sum of all places
orbit web examples/dents/dents.or
python3 -m http.server -d examples/dents 8099    # http://localhost:8099
```

In the window 1 to 5 choose pull, hit, throw, drive and look. The arrows drive the car and
space brakes, S is slow, B held goes back in time and R begins again. The right button looks
around and the wheel goes nearer.

A page on a phone gets the light form: fewer points and fewer small steps, about half the work.
The sum is the same in the page as in the window: every point is in the same place.
`tools/wasm_conformance.sh` checks that.
