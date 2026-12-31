# swordplay

Fighting with a blade in the hand: blows that follow on each other, a guard, a parry in time, a leap aside and spells.
It knows of no model, no picture and no foe. It says what happens and when, and the game does it.

```orion
style = read_style(embed "warden.style")            # a result: what is wrong in the file is told with its place
edit me = swordsman(style)

loop n in fences(edit me, style, Wish{asks: ["light"], guards: false, way: way}, 1 / 60):
    choose n:
        begins(name) then ...                       # the arm goes back
        lands(name) then ...                        # the blade is where it hits
        lacks(what) then ...                        # breath, power or time

choose meets(edit me, style, 12, from, ahead):      # somebody strikes at one
    parried then ...
```

What one can do is a text:

```
fighter warden:
    life = 100
    parries = 0.24
    guard = "guard"
blow cut_a:
    asked = "light"
    lands = 0.19
    opens = 0.34
    ends = 0.62
    then = {"light": "cut_b", "heavy": "sweep"}
    harm = 1
```

| Kind | What it is |
| --- | --- |
| `fighter` | `life`, `breath`, `power` and how fast they come back, how long a guard `parries`, and the movement of the `guard` |
| `blow` | `lands`, `opens` for what follows and `ends`, in seconds; `then` says what follows on which action |
| `spell` | takes `power` in place of breath, and `waits` so long before the next |
| `leap` | nothing hits one while it is `safe` |
| `reel` | what one is thrown into by a blow |

- **An action asked for a little too early is kept** until the stroke before it opens.
- **`hits`** is how far into the movement the blade is where it hits. It is seen there just when the blow `lands`, however long that takes.
- **`held`** is what a blow goes over into while its button is still down (`Wish.holds`), and `charges` for how long that one can be held back. Meanwhile `is_held_back` is true, one stands still, and a leap still comes out of it.
- **`back`** is the movement that takes the blade home again, from `settles` seconds after it has landed. A leap comes out of a blow only early on the way up, or late on the way back: who strikes sees it through.
- **`leaves = 1`** lets a leap come out of a blow at any time: for light ones, in a game that is to answer at once.
- **`flow`** grows when the next blow is asked for just as the one before is done, and `harm_now` with it.
- **`goes`** is how many metres a stroke takes one along; `goes_now` is how fast that is just now.
- **`bites`** holds the blade for a moment where it hits: that is where the weight of a blow comes from.
- **`move_shown`** says which movement of the model to show, and how far into it.
- **`style_with`** gives the style of one who has learnt more: `{"rime.harm": 1.3, "life": 1.1}`, as [`talents`](talents.md) hands it out.
