# 200,000 lights

They follow the mouse, swirl round it, and are pushed away while a button is held. The
graphics card moves and draws all of them, with functions that are written in Orion like the
rest: `lights.or` is the whole of it.

```sh
orbit run examples/lights/lights.or     # in a window
orbit web examples/lights/lights.or     # makes lights.html
python3 -m http.server -d examples/lights 8099      # http://localhost:8099/lights.html
```
