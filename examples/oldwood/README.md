# An old spruce forest at eye level

A small place in a dense forest: a mound of bushes, a mossy log, a stump, red flowers and blue haze
between the stems. What grows there is from the kit [`oldwood`](../../kits/oldwood/README.md), and
`oldwood.or` says how the ground lies, where it is open and what is placed by hand.

```sh
orbit run examples/oldwood/oldwood.or                          # in a window
orbit run examples/oldwood/oldwood.or still a.png 960 540      # one picture to a file
orbit web examples/oldwood/oldwood.or
python3 -m http.server -d examples/oldwood 8099                # http://localhost:8099
```

The mouse turns, and W and S walk.
