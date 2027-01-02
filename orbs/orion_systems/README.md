# orion_systems

`component`, `event`, `singleton` and `system` as plain Orion. The driver gives it the program's own files before the lexer sees
them, and what comes out is read as if somebody had written it.

- **Every line stays where it is**, so an error is told at the line that was written. What is made goes last in each file, and
  what the whole program shares (`Game`, `Entity`, `Event`, `step`) last in the program.
- **A system becomes three functions**: its own with the types filled in, `all_<name>` that goes round over the columns, and
  `run_<name>` that takes what it asks for out of the game.
- **On all cores**: a system that changes only its own thing becomes a `loop parallel` over stretches of 256, in a function whose name
  ends as `by_itself` in `orion_lanes`. That one lets it go on several cores only if its turns do nothing but reckon.
- **What a step gathers** (`Known`) is no part of `Game`: it is made anew in each step, and dropped when what is in it changes.
- **A column for each component**, of `world`, and nothing is looked up by name when the game runs.
- **Who changed what**: when it is `watched`, as under `orbit run`, each system asks after its turn whether somebody has chosen a thing
  (`orbs/world/why.or`), and then tells what it has. A program that is built has none of it.
- `without_systems(files)` does it all, and `has_systems(src)` says whether there is anything to do.

What the words mean: [docs/ENGINE.md](../../docs/ENGINE.md).
