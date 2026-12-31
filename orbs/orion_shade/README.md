# orion_shade

What `shader_of(f)` becomes. A pass between the lowering and packing: the finished IR of
`f`, and of every function it calls, is written as a small text that lies in the program as
a constant. The orb `shader` turns it into Metal, WGSL or SPIR-V when the program runs, so
one build of a program fits every card, and nothing binary is made here.

One line a step, words with a space between. Values have the number of their instruction:

```
orion shader 1
stage compute 1 move
input 0 write list xs whole 4
function 0 whole whole
var 13 whole
let 0 whole given 0
let 1 whole int 2
let 2 whole imod 0 1
let 3 whole int 0
let 4 truth iis 2 3
if 4
let 8 whole idiv 0 1
set 13 8
else
set 13 0
end
return 13
done
```

- **Control flow** is put back together from the labels: a graphics card wants `if` and
  `loop`, not jumps. What is read outside the block it was made in becomes a `var`.
- **A list or a picture is never a value.** Each function gets one version for every set of
  inputs it is called with, so `b0` is known where it is read.
- **Refused here**, with the place of `shader_of` and the name of the function: what the
  text has no word for. The tests are `tests/suite/negative/shader_*.or`.
- `require` is left out: a card cannot stop.

With `--shader-lines` (`orbit build --nsight`) each function also says where it is written, for a tool that shows it: after `function`
comes `from 12 0 10 orbs/render/render.or`, its line, its column, the line of the first `said` and the file, then its own
lines after `said `, and `at 14` stands before what line 14 becomes. `shader_spirv` hands it on as NonSemantic.Shader.DebugInfo.100.
