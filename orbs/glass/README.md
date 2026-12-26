# glass

What one sees through, and that bends what is behind it: windows, bottles, balls, ice and gems,
clear, coloured or frosted. Drawn with [`render`](../render/README.md).

```orion
type State: render: Render, box: Model, look: Look, wall: Given, panes: Given

define begin(_s: Screen) -> State:
    wall = keep_data(loop i in 0 until 9: collect copy(vec3(i - 4, 1, -3), vec3(0.5, 2, 0.5), vec3(0.8, 0.3, 0.1)))
    panes = keep_data([copy(vec3(0, 1, 0), vec3(2, 2, 0.02), vec3(0.8, 0.95, 0.88))])
    State{render: new_render(), box: model(box_mesh(vec3(1, 1, 1))), look: glass_look(), wall: wall, panes: panes}

define frame(it: State, s: Screen) -> State:
    edit now = it
    v = view(s, eye_round(vec3(0, 1, 0), 0.3, 0.1, 6), day(16))
    draw_scene(edit now.render, v, [copies(it.box, it.wall, matte), glazed(copies(it.box, it.panes, matte), it.look, frosted_glass(0.4))])
    now
```

- **The light is followed** into the glass, through it, round inside it where it cannot get out,
  and on to what it meets behind. So a ball turns the world upside down, a block shows its edges, and
  what is beside the picture is seen as the blocks that light bounces on.
- **Frosted glass** shows what is close behind it more clearly than what is far away, and a lamp
  behind it as a large spot. It costs no more than clear glass, however frosted it is.
- **The colour of an item** is what is left of white light after `deep` metres. A thick piece is darker
  than a thin one, and its edges are darkest.
- **It comes last** in what `draw_scene` gets. What is before it in the list is seen through it, smoke and
  trails too.
- **`wavy`** makes a pane as uneven as those in old houses, and `splits` brings the colours apart, as in
  crystal.

| | |
|---|---|
| for a program | `glass_look` `glazed` |
| kinds of glass | `Glass` `window_glass` `frosted_glass` `solid_glass` `thin_glass` |
| in a look of your own | `glassy` `stand_glass` `Pane` `Melt` `melted` |

`form` says what the light goes through: `"box"` for panes and blocks, `"round"` for balls, gems and any one
lump, `"thin"` for what is hollow, as a bottle. For a model that is not one metre large, `fills` says
how large it is.

`glassy` takes a `Skin`, so dew, scratches and dirt on a window are made as on any surface: `rough` and
`facing` are those of the glass just there, and `colour` is what lies on it.

What it does not do: glass seen through glass is only the nearest of the two, it throws no shadow and no
spots of light, and what was hidden from the eye is guessed.

`tools/screen_test.sh` looks at what it draws, natively and in a page.
