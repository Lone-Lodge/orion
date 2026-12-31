# gpu

The graphics card, with shaders written in Orion.

```orion
type Dot: at: Vec2, size: f32, colour: Vec4
type Spot: at: Vec4, uv: Vec2, colour: Vec4

define place(corner: number, item: number, dots: list of Dot) -> Spot:
    d = dots[item]
    c = square_corner(corner)
    Spot{at: vec4(d.at.x + c.x * d.size, d.at.y + c.y * d.size, 0, 1), uv: c, colour: d.colour}

define paint(s: Spot) -> Vec4: s.colour

dots_look = look(shader_of(place), shader_of(paint))
```

| | |
|---|---|
| [`gpu`](docs/gpu.md) | drawing and counting on Vulkan, Metal and WebGPU |
| [`shader`](docs/shader.md) | what a shader can do, and what is refused |
| [`soon`](docs/soon.md) | large things made on another core and laid on the card a little at a time |
