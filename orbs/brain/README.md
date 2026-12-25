# brain

Small neural nets for the figures of a game, that learn while it runs. A brain is some
numbers in and some numbers out: what one sees, and what one thinks of it. It learns in four
ways: from what comes of what it does, from somebody who praises and scolds, from being shown
the right answer, and from one generation to the next.

```orion
edit b = new_brains([5, 8, 1], length(pups), 7)     # five in, eight cells between, one out

worth = ask_brain(b, i, look_of(thing))[0]          # what it believes will come of it
write_down(edit diary, i, look_of(thing))           # it goes for that one
came_of_it(edit diary, i, -0.8)                     # and it stung
_ = practise(edit b, diary, i, 1, step)             # it thinks back, a bit in each step
```

`examples/puppies` is a glade where this can be seen: a puppy that has been stung by a
thistle keeps away from nettles too, which it has never met.

- **The same everywhere.** Only plus, times and divide in 32 bits, and no clock and no chance
  but the `seed` you give. A game learns the same, to the last bit, on its own and in a page.
- **Many at once.** All the brains of a `Brains` lie in one list, one after the other. It is a
  value: keep it, go back to it, or try something on a copy.
- **What it learns is about looks, not names.** Give it colour, size and how sharp something
  is, not its number, and it has a guess about what it never met.
- **Nothing throws it off.** A surprise counts for 1 at most, and a step is smaller the more
  comes in, so weights stay within reason. Keep what goes in and what is wanted between about -1 and 1.

| | |
|---|---|
| to have one | `new_brains` `copy_brain` |
| to ask it | `ask_brain`, and `inside_brain` for every cell, to draw |
| to show it what is right | `teach_brain` |
| to let it find out | `new_diary` `write_down` `came_of_it` `practise` |
| when only the best is known | `breed_brains` |
| to keep | `brains_text` `brains_from` |

## How to have it learn well

- **Let it know from birth that most things mean nothing**: write some looks by chance in a new
  diary. Without them, one thorn makes it afraid of all there is.
- **Let it dare.** Add a bit of chance to what it believes, and more the longer nothing
  happens, or it never finds out that it was wrong.
- **What it did before counts too.** With `fades` in `came_of_it`, some of what comes goes to
  the steps that led there.
- `practise` picks from the diary by chance, the newest the most. Old and new together is what
  keeps it from forgetting the one when it learns the other.

## With `mind`

`mind` knows what there is, where, and how to get it done. Set `led` on a mind, and it leaves the
choice to you:

```orion
all = choices_of(g.minds, mb, g.fx, book, g.at, id)
edit best = 0
loop n, c in all:
    if ask_brain(b, i, seen_of(c))[0] > ask_brain(b, i, seen_of(all[best]))[0]: best = n
take_up(edit g.minds, id, all[best])
```

`seen_of` is yours: numbers for what the choice is about, and from the `Choice` how far it is,
how one feels about it and how many are on it already. The rules still see to it that what is
picked can be done.

## How long it takes

On one core in the cloud, for 1,000 brains with ten in, sixteen cells and one out: 0.9 ms to
ask each of them once, and 7 ms to teach each of them once. A figure need not think in every
step. The twelve puppies cost next to nothing.

## What it does not do

It has no layers for pictures or words, nothing that remembers from one question to the next,
and no graphics card. A few hundred cells is what it is made for. It learns what is good now
and what led there, but it does not plan: that is for `mind`.
