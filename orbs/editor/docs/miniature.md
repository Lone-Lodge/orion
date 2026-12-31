# miniature

Small pictures of what a pen builds, for a button to take it by. Nobody draws them: a pen of [`rules`](../../building/docs/rules.md) lays a short line
on a bit of flat ground, the rules build it, and that is what is seen. A pen that puts something on a wall or a house shows only
what it put there, and one that bites shows what is left.

The tool Build in [`editor`](editor.md) has them for every pen by itself, through [`mason`](mason.md).

```orion
use editor
use building

define main():
    pens = [pen("Wall", "Build", PenWay.draws, drawn(0, "wall", []))]
    walls = (site: Site) -> list of Rule: [Rule{kind: "wall", makes: (p: Part) -> list of Part: [shown(new_part("stone", p.at, p.size), Form.block, vec3(0.6, 0.6, 0.5))]}]
    seen = pen_miniature(pens[0], pens, walls, (all: list of Line) -> list of Line: all, (_on: text, _kind: text) -> maybe Fitting: none)
    print_line("{length(seen[0].pieces)} pieces")
```

With a graphics card, keep one `new_miniatures()`, and when `can_draw_miniatures` is true, `miniature(with_these, seen)` is a picture for
`image` in [`ui`](../../ui/docs/ui.md). Ask for one in each picture of the game, before its own is begun: a house of many hundred parts takes a moment.

| | |
|---|---|
| what is in it | `Miniature` `pen_miniature` `in_forms` |
| the picture | `Miniatures` `new_miniatures` `can_draw_miniatures` `miniature` |
