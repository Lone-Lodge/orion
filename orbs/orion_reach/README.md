# orion_reach

What an orb that somebody else has made may reach of the computer. The driver asks it about every orb that lies in
`orbs_pkg`, where `orbit get` puts packages. Orion's own orbs and the project's own files are never asked.

```toml
[allow]               # the project's Orbit.toml, written by `orbit add`
weblib = "net"
```

- **The words** are `files`, `net`, `programs`, `computer` and `native`. A package says in its Orb.toml what it wants, `uses = "net"`.
- **Everything is followed**: from each function of the orb, through Orion's own orbs, to the C function at the end.
  `reach_said` knows which word that one belongs to. A new `external define` in our orbs has to be put in one of its lists.
- **What is filled in elsewhere counts too**: what a value at the top, a field or a parameter is when nobody says.
- **`native`** is all that nobody can check: an `external define` of its own, `call_ptr`, the compiler's own `__words`, the slots
  of others, and tables and slots that do not say what they hold, since a text taken for a function would run it.
- **`embed`** takes only files in the orb's own folder, whatever is allowed.
- Its name may not be that of another orb, or it would be called in place of it.

What it is not: a locked box while the program runs. A function that the game hands the orb goes with it, an orb may be slow or
use much memory, and a fault in the compiler or in our C code may let something through. Code that players bring is run by
`lockbox`. `tools/strangers_test.sh` has the ways round it that have been tried.
