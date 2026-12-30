# orion_debug

Makes what a debugger reads out of the notes the compiler leaves in a program.

```
orion_emit_llvm --debug -> orion_split -> orion_debug -> clang
```

| | |
|---|---|
| the types a program tells of | `types_told(program)` |
| the program, or one part of it, for clang | `with_debug(program, told, folder, for_windows)` |
| the same of the calls alone, for a program nobody debugs | `with_places(program, folder, for_windows)` |

`orbit debug` uses the first, and every other build `with_places`: when a program stops, `orbit run` says the whole way
there, and `orbit way` reads it out of what a player sends (`runtime/orion_way.c`). The compiler writes where each line stands, in which block, and what each name is, as lines that
clang skips (`lib.or` shows them). Here they become DWARF for lldb and gdb, and on Windows a `.pdb` for Visual Studio, VS Code and
WinDbg.

- **Numbered for each part alone**, so a part of a game whose code did not change is not made again.
- **What the compiler wrote by itself** stands in no file, and a debugger goes past it.
- **The program's own functions are left as they are written** and the orbs are made fast, so a game can be played while
  somebody debugs it. `orbit debug --deep` leaves all of it.
- How values look is another matter: `runtime/orion_lldb.py` for lldb and `runtime/orion.natvis` for Visual Studio.
