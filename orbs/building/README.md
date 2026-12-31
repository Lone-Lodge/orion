# building

Walls, houses and rooms from a line, made by rules or by hand.

```orion
define fence(p: BuildPart) -> list of BuildPart:
    loop b in bays(p, "post", 1.5):
        collect shown(cut(b, "post", vec3(0, 0, 0), vec3(0.15, b.size.y, 0.15)), Form.block, vec3(0.4, 0.3, 0.2))

define my_rules(_site: Site) -> list of Rule: [Rule{kind: "fence", makes: fence}]

built = build([drawn(1, "fence", [vec3(-20, 0, 0), vec3(20, 0, 0)], 1.2, 0.2)], ground, my_rules)
```

| | |
|---|---|
| [`rules`](docs/rules.md) | draw a line, and rules build the rest |
| [`hinges`](docs/hinges.md) | doors that open for who comes |
| [`dress`](docs/dress.md) | streets, rooms and glades filled with things |
| [`craft`](docs/craft.md) | draw, pull, snap, undo |
| [`handwork`](docs/handwork.md) | pens for whatever is made of lines |
| [`joins`](docs/joins.md) | what is pulled close is joined |
| [`scaffold`](docs/scaffold.md) | what is built goes up piece by piece |
