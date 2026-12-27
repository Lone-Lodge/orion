# Apples

A small and plain game: apples fall from a tree and a basket catches them. It says so in one line,
`new_render(effort: simple())`, and the buttons (1 to 4 in a window) show what `middle`, `full` and
`by_device` add and cost.

```sh
orbit run tests/speed/apples/apples.or     # in a window
orbit web tests/speed/apples/apples.or
python3 -m http.server -d tests/speed/apples 8099       # http://localhost:8099
```
