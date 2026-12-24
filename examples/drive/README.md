# A car on hills

A car on four sprung wheels with a trailer, ground of 29,000 triangles, a bridge of planks
that hang in each other, a mill with a motor, a heavy ball on a chain, and fences that
break: `physics`, `world` and `math`. Drive, and go back in time to before you did.

```sh
orbit run examples/drive/drive.or     # how long a step takes, and the sum of all places
```

In a page:

```sh
orbit web examples/drive/drive.or
python3 -m http.server -d examples/drive 8099      # http://localhost:8099
```

Arrow keys or a knob for the thumb, space for the brake, R to get back on the wheels.
