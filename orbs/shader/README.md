# shader

Functions in Orion that run on the graphics card. `shader_of(f)` is a word of the compiler:
it turns an ordinary function into a shader, and what a card cannot do is refused when the
program is built.

```orion
type Dot: at: Vec2, size: f32, colour: Vec4
type Spot: at: Vec4, uv: Vec2, colour: Vec4

# Where each corner of each thing goes.
define place(corner: number, item: number, dots: list of Dot) -> Spot:
    d = dots[item]
    c = square_corner(corner)
    Spot{at: vec4(d.at.x + c.x * d.size, d.at.y + c.y * d.size, 0, 1), uv: c, colour: d.colour}

# The colour of each pixel in between.
define paint(s: Spot) -> Vec4:
    if magnitude2(s.uv) > 1 then vec4(0, 0, 0, 0) else s.colour

# Once for every item of a list, all at the same time.
define move(i: number, edit dots: list of Dot, air: Air):
    dots[i] = Dot{..dots[i], at: add2(dots[i].at, scale2(air.wind, air.step))}
```

Which of the three it is shows in how it is written:

| | takes | answers |
|---|---|---|
| corners | `corner` and `item`, then what it reads | a record that begins with four `f32`: where |
| pixels | that record, then what it reads | four `f32`: the colour |
| counting | its place `i`, then a list to `edit`, then what it reads | nothing |

After those come lists, records and `Picture`s: whatever the draw is given, by name. If the
corners and the pixels both ask for `air`, it is one and the same.

The functions stay ordinary: call `move` in a loop on the processor, in a test, and it does
the same thing. They may use other functions, `math`, loops, `choose` on plain names.

**What a card cannot do**, and the compiler says so: texts, tables, making lists, printing,
functions as values, a function that calls itself. Data has to be in 32 bits: `f32`, `i32`,
`u32`. While all are written at the same time each writes only its own place, `xs[i]`, and
reads the others from a list that nobody writes.

**What differs from the processor**: a `number` is 32 bits there. A sine is right to about a
thousandth. `require` is not checked, and to read outside a list stops nothing: it gives
some other item or zeros.

Pictures: `colour_at(p, x, y)` with 0 to 1 over the picture, smoothed, and `pixel_at(p, x, y)`
for one pixel. `lets_past(p, x, y, deep)` asks a `depth_picture` how much of the four pixels around a
place is no nearer than `deep`, 1 in the light and 0 in the shadow: a card has a part made for it.

`Layers` are pictures of one size in one input, each with smaller versions of itself: what
covers a surface over and over. `spread_at(p, layer, on, across, down)` goes on for ever, and
weighs in all that lies between one pixel and the next, `across` and `down`, so that nothing
flickers far away. A pixel can ask how much something changes to the next with
`change_across(v)` and `change_down(v)`.

The orb [`gpu`](../gpu/README.md) does the rest. For a driver of your own, `read_shader`,
`shader_inputs` and then `shader_spirv` (Vulkan), `shader_metal` or `shader_wgsl` (pages).
How the compiler does its half is in [`orion_shade`](../orion_shade/README.md).
