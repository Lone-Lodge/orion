# people

Bodies to look at: skin, faces, hair and clothes, for one or for thousands.

```orion
# Once:
mannes = mannes_on_card(orion_body())
put(edit crowd.figures, who, id, figure(manne_build(mannes.manne, 1.8), at, ahead, paint))

# In each picture:
all = skeletons(g.crowd, g.bodies, g.who)
draw_scene(edit g.render, v, scene + dressed_crowd(g.mannes, g.crowd, g.who, all))
```

| | |
|---|---|
| [`mannequin`](docs/mannequin.md) | a body for any figure |
| [`face`](docs/face.md) | faces that look, blink, feel and speak |
| [`hair`](docs/hair.md) | hair, manes and fur |
| [`flesh`](docs/flesh.md) | muscles under the skin |
| [`folk`](docs/folk.md) | whole people: head and body |
| [`portrait`](docs/portrait.md) | people made elsewhere, as a MetaHuman |
| [`extras`](docs/extras.md) | crowds of figures from Blender |
| [`mini`](docs/mini.md) | painted miniatures |
