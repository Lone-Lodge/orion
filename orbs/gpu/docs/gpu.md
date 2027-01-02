# gpu

Drawing and counting on the graphics card, with shaders written in Orion: Vulkan on Windows,
Linux and Android, Metal on Mac, WebGPU in a page. The same program runs on all of them.

```orion
use gpu
use math
use gpu
use window

type State: dots: list of Dot, dots_look: Look

define begin(_s: Screen) -> State:
    State{dots: some_dots(), dots_look: look(shader_of(place), shader_of(paint))}

define frame(it: State, s: Screen) -> State:
    background(vec4(0.05, 0.05, 0.1, 1))
    draw(it.dots_look, 6, length(it.dots), [data(it.dots)])
    if pressed(s, "space"): State{..it, dots: some_dots()} else it

define main():
    show("Dots", 1280, 800, begin, frame)
```

`orbit run dots.or` opens a window, `orbit web dots.or` makes `dots.html`. How `place` and
`paint` are written is in [`shader`](shader.md).

- **`show(title, width, height, begin, frame)`** is the whole program: `begin` makes the
  first state, `frame` draws one picture and answers with the state for the next.
- **`look(corners, pixels)`** is how something is drawn. `deep: true` lets what is near hide
  what is far, `light: true` adds its colours to what is behind, `plain: true` puts its four
  numbers as they are, `holes: true` leaves out what is empty in a `deep` look: it hides nothing
  and throws no shadow. Make it once.
  `onto: Onto.usual` says that it is only drawn on a `picture` or the screen, `onto: Onto.bright`
  only on a `light_picture`: a page then makes it once instead of twice, and starts sooner.
- **`look_without(look, names)`** is the same look where the named functions do nothing, for what a
  scene does not have. It is made beside the program: draw with the whole one until `is_made` says yes.
- **`draw(look, corners, items, given)`**: so many corners for each of so many things. Six
  corners are a square, `square_corner` says where they are.
- **`draw_counted(look, amount, given)`** draws as many as the card itself has counted: a
  `work` writes one `Amount` in a kept list, and nothing has to come back to the program.
- **`work(f)`** and **`compute(work, given)`** let the card count: once for every item of
  the list it writes.
- **`compute_counted(work, turns, given)`** takes only as many turns as a `work` has written
  in `turns` with `turns_for(n)`.
- **`part_of_list(g, first, count)`** is a stretch of a kept list as a list by itself, so that
  many short lists are written and counted by the card in one go.

**What the driver has made of the shaders** is kept between starts, natively, in the player's own folder for such things, so the next start makes none. `ORION_SHADERS` is
another folder, and `ORION_SHADERS=` keeps nothing.

**What shaders read** is given in the order they ask, first those of the corners:

| | |
|---|---|
| `data(xs)` | a list for this picture only |
| `one(x)` | one record for this picture only. A shader reads it as fast as a number of its own, up to 16 KB, so what is the same for all it draws belongs here and not in a list |
| `keep_data(xs)` | a list that stays on the card; `replace_data` changes it, `write_data` a part of it |
| `breathe()` | within something that takes long: a picture of the loading screen or the first menu, if it is time for one. `keep_data`, `picture`, `look` and `work` do it by themselves |
| `keep_room(like, n)` | room for `n` items like those of the list `like`, for a `work` to write in |
| `picture(w, h, pixels)` | a picture; `draw_on(p)` draws on it, `draw_on_part(x, y, w, h)` on a part of it, `draw_on_screen()` goes back, `copy_part(from, from_x, from_y, w, h, to, x, y)` moves a part of one to another |
| `show_beside_window(n, p)` | shows a picture in a window from `window_beside` in [`window`](../../window/docs/window.md), until it gets another; `is_shown_beside(n)` says that the screen has it |
| `keep_to(room)` | for a tool beside a program: all that goes on the screen lies in a part of it, a `ScreenRoom` in pixels, until `keep_to(whole_screen())`. `screen_in(room, s)` is the screen as the program is to see it |
| `new_layers(format, w, h, n)` | `n` pictures of one size with their smaller versions, read as `Layers`; `fill_layer` puts something in each |
| `light_picture(w, h)` | the same for light: numbers far above 1, 16 bits each, for shaders to read |
| `depth_picture(w, h)` | only how deep what is drawn on it lies, 0 to 1: nothing is coloured, so it takes half the time or less, and shaders ask it with `lets_past`. For shadows |
| `speed(closely)` | what the last pictures took. With `each_look: true` also what each look and work takes by itself on the card, and the file and line of its shader |
| `card_is_there()` | whether pictures can be put on a card yet: not before the window is open, nor in a test |
| `card_took()` | how many milliseconds the card worked on a picture, or 0 where nobody knows. For choosing how much to draw: a picture may be late for other reasons than the card |
| `screen_peak()` | how many times stronger than white the screen shows light: 1 on most, 3 in a page on an HDR screen from the picture after one asks |

What `data` and `one` lend lasts for the picture it was made in. Kept in the state and drawn with in a
later one it stops the program, which says which shader it was given to.

`times_written(g)` is another number when what is kept has been written since, by the program or by
the card, so what follows from it need not be made anew as long as it is the same. It is -1 when that was given back.

**When a driver refuses a shader** in a page, as a telephone's may do with one that is right but long, the page
names the shader and the program goes on without what it does. Keep a `work` short: split it in two.

**When the card is lost**, because the driver was updated or stopped answering, the program begins
anew: `begin` is called again, and only what was saved is still there. So it is in a page, on Windows
and on Linux, at most three times a minute.

What is kept is given back by itself when the program has it no longer, as any other value, so a level that is begun
anew leaves nothing behind. `forget` does it at once, for what is large and made many times in one picture, and
`kept_now` counts what there is. `read_data`, `read_pixels` and `screen_pixels`
fetch from the card and wait for it, so they are for tests and tools.

**Packed pixels** take a quarter of the memory, on the card and on the way to every pixel that
reads them. Cards on desks read `bc7` (colours) and `bc5` (two numbers), those in phones `astc`
and `eac`, and all read `colour` and `plain`: ask with `takes_pixels(format)`. `fill_layer`
takes them from a kept list, so a `work` can pack them on the card itself. The orb
[`material`](../../materials/README.md) does all of it.

**Hard to do wrong.** Every draw checks that it was given as many things as the shaders ask
for, of the right shape and size, and says which one is wrong by name. There is no layout to
write: a shader reads the records as Orion keeps them. x goes to the right, y up, both from
-1 to 1, and z from 0 (near) to 1 (far), whatever the card says.

Good to know: an empty list is one item of zeros in a shader. A list of plain numbers has to
say what it holds, `xs: list of f32 = []`, or its numbers take 64 bits and the draw says so.

`card_start(width, height)` in place of `show` draws without a window. `ORION_GPU_CHECK=1`
lets the driver check every call, where Vulkan's validation layer is installed.
In a page `read_data` and the other two need a browser that can wait (Chrome and Edge can).

**In NVIDIA Nsight Graphics** (free, from NVIDIA; RTX 20 and later) start what `orbit build --nsight game.or` made. Each pass stands there
by the picture it draws on, each look and work by its function, a picture or a list by what the first shader that
was given it calls it (`before in gather_over`), and a shader shows Orion's own lines. `ORION_GPU_NAMES=1`
writes the same names out as text, without Nsight. A program built as usual has none of this, nor its own code in it.

The C is `runtime/gpu_vulkan.c`, `gpu_metal.m`, and `orion_screen.js` for pages.
`tools/screen_test.sh` compares the card with the processor.

What the makers of cards give away, on Windows: `upscalers()` says which there are for this card, `upscale` makes a sharp picture out of few pixels with one of
them, `use_frame_gen(true)` shows pictures in between and `use_reflex("on")` shortens the way from the hand to the screen on NVIDIA's cards.
`show_in_step(false)` shows each picture at once and not in step with the screen, `set_filtering(16)` reads surfaces that go away from the eye in more places, and `card_memory()` tells how much of the card the program has.
[`render`](../../render/docs/render.md) and [`settings`](../../ui/docs/settings.md) do all of this for a game. The libraries are not in this repo:

1. Lay these in a folder of your own: from AMD's [FidelityFX SDK 1.1.4](https://github.com/GPUOpen-LibrariesAndSDKs/FidelityFX-SDK/releases/tag/v1.1.4) `amd_fidelityfx_vk.dll`,
   the last with Vulkan, and from NVIDIA's [Streamline](https://github.com/NVIDIA-RTX/Streamline/releases), `bin/x64`, `sl.interposer.dll`, `sl.common.dll`, `sl.dlss.dll`,
   `nvngx_dlss.dll`, `sl.reflex.dll`, `sl.pcl.dll` and `NvLowLatencyVk.dll`. Take their licences too, as `.txt` or `.md`. One of the makers alone will do.
2. Set `ORION_UPSCALERS` to the folder. `orbit run` uses them from there, and `orbit package` lays them beside the game.
3. **Before the game is sold with NVIDIA's**, read their licence: they are to be told, and want to see how their mark is shown. The mark, `makers()`, stands on the
   loading screen and in the menu by itself, from [`loading`](../../ui/docs/loading.md) and [`overture`](../../ui/docs/overture.md). A game with others of its own shows it there.
