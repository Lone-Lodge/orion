# soon

Large things for the graphics card, made on another core and laid there a little for each picture. A forest that is grown, a
figure that is read or a face takes some tenths of a second to make, and a game that does it in the middle of a walk stands
still meanwhile. The same code natively and in a web page.

```orion
define made_oak(n: number) -> Tree: planted(grown(oak(), n))

edit tree = unmade()                               # kept in what the program draws with

# In every picture from when it comes near:
choose there(edit tree, made_oak, 3):
    some(t) then draw_it(t)
    none then draw_nothing()                      # not yet
```

What makes it is written as always. `keep_data`, `keep_room`, `picture`, `look`, `look_without` and `work` in it are noted, and
the program puts them on the card.

| | |
|---|---|
| `unmade()` | something that is made when it is first asked for |
| `there(edit l, make, given)` | begins `make(given)` the first time, and gives what came of it every time from when it is done |
| `soon(make, given)` | begins at once, and answers with a `Soon` |
| `came(edit s)` | what came of that, once; `none` until all of it lies on the card |
| `made_at_once(edit s)` | the same for who cannot go on without it |
| `wait_always()` | from here on everybody waits: for films, tests and pictures taken by themselves |
| `each_picture` | how much is laid on the card for each picture, by all together: 4 MB |

## Watch out for

- **Ask before it is needed.** Ask as the next room comes near, and there is nothing to wait for when one is there.
- **It is made with a copy** of what it is given, as in `aside`. Give it a number and not the whole game.
- **It makes, and does not draw.** Lists, pictures, layers and shaders may be made, and `compute` is done when they are laid on
  the card. `data`, drawing and reading back from the card stop the program with a word about it: the program does those with
  what it got.
- **What is worked out once for all and kept in a slot comes along**, so the program does not do it again. What the program has
  in a slot already stays.
- One thing at a time uses less memory: ask for the next when the one before is there. A helper with nothing to do for twenty
  seconds is closed in a page, since its memory never becomes smaller.
- With no helpers, on one core or where a page may have no workers, it is made when it is asked for, and laid on the card a
  little at a time all the same.

## How it is made

What is made aside has a number from the beginning, `2^42` and up, and `Given`, `Look` and `Work` hold it. When the program has
put the thing on the card it says which row the number is (`gpu_same_as`, in `runtime/screen.h`), so nothing that was made has to
be gone through. The items of a list are in no answer the program reads: they
lie in a crate under that number (`aside_crate`), in a page outside of the program's memory, and go to the card from there a piece at a
time. One tree is 90 MB, and to read that would hold up a picture. The values that give it back when nobody holds it any longer are made as the answer is read
(`aside_stand_for`, in `runtime/orion_aside.c`), so what is let go of half done leaves nothing behind.
