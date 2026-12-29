# orion_systems

`component`, `event`, `singleton` and `system` as plain Orion. The driver gives it the program's own files before the lexer sees
them, and what comes out is read as if somebody had written it.

- **Every line stays where it is**, so an error is told at the line that was written. What is made goes last in each file, and
  what the whole program shares (`Game`, `Entity`, `Event`, `step`) last in the program.
- **A system becomes three functions**: its own with the types filled in, `all_<name>` that goes round over the columns, and
  `run_<name>` that takes what it asks for out of the game.
- **A column for each component**, of `world`, and nothing is looked up by name when the game runs.
- `without_systems(files)` does it all, and `has_systems(src)` says whether there is anything to do.

What the words mean: [docs/ENGINE.md](../../docs/ENGINE.md).
