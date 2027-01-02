# data_files

What a game has many of, kept in files: its swords, its foes, its cards. One line of code says what a sword is, and the swords
themselves stand in `.data` files beside the program.

```orion
data Sword:
    harm: f32 = 10
    weight: f32 = 1
    model: text
    burns: maybe f32

data Foe: life: f32 = 50, wields: Sword, drops: list of Sword = []
```

```
sword plain:
    model = "plain"

sword fire like plain:      # plain, and it burns
    burns = 4

foe robber:
    wields = "fire"
```

- **A value that is not said** is the one after `=`, `none` for a `maybe`, and has to be said when there is neither.
- **`like`** takes all of another, but for what is said here. Change `plain` and `fire` follows.
- **One is named by its name.** `wields = "fire"` in a foe gives the sword itself: `foe.wields.harm`. A name that no file has is told,
  with its file and line.
- **All files `.data`** beside the program are read together, whatever they are called. They are packed with the game.
- **While the game runs** under `orbit run` they are read again when they are saved, by you, the editor or an AI. What cannot be read is told,
  and the game goes on with what it had.

In a game:

```orion
component wields: Sword                     # in the scene: wields = "fire"

system strikes(it: Strike, wields, swords: all(Sword)):
    log("{wields.name} does {wields.harm}, and there are {length(swords)} swords")
```

`wields` is the sword as it is now: pull its harm in the editor, and the next blow is harder. A system gives somebody another one with
`add_components(edit world, me, Entity{wields: some("great_fire")})`. `swords["fire"]` is one by its name.

## Rules in a sword

With `use combat` a row may have rules in it, written as in [`ability`](../../combat/docs/ability.md), and they hold for who has it:

```
sword plain:
    harm = 10
    rule catches:               # fire that the guard keeps out is taken by the sword
        when = blocks("fire")
        do = [give("flaming")]

sword fire like plain:          # that rule too
    rule burns:
        when = hits("blow")
        who = them
        do = [give("burning")]
```

- Who has `wields = "fire"` and `states` in the scene is in the state `sword_fire`, marked `sword`, until it has another.
- A number of the sword that the `.rules` know is added to that of its owner: with `number harm` there, `by = "harm"` in an ability strikes as hard as
  the sword in the hand.
- `change catches:` and `remove catches` change and take away a rule that comes with `like`.

The editor shows them as tables: [`table_tool`](../../editor/docs/table_tool.md).
