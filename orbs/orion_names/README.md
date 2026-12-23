# orion_names

Which names in a program are the same name. The language server's *find all
references* and *rename* are this orb.

```
use orion_names

sheets = [names_sheet("orbs/shapes/lib.or", source), names_sheet("main.or", other)]
found = names_find(sheets, "main.or", line, col, facts)
why = names_refuse(sheets, found, "side")    # "" when the name may become `side`
```

Lines and columns count from 0, columns in bytes. The sheets are the files where
the name is written, and the new name too when `names_refuse` is asked.

## What is the same name

- A **parameter** is also its name in the calls, `f(by: 2)`.
- A **field** is one type's field. `size` of `box` is not `size` of `ring`. When
  more than one type has it, `facts` must say which one is read:
  `orion <file> refs` prints a `FIELD` line for each.
- A **local** name belongs to its declaration.
- The names in the holes of a text count, `"{b.size}"`.
- A program's names are seen in its own file, an orb's everywhere.

## What is refused

It reads tokens and never guesses. `names_refuse` says no, and why, when the new
name is a word of the language or already stands for something, when the name is
built in or is a C function's, and when it is not sure of every use. The compiler
does not read the `example` lines of a program it builds, so a field that several
types share cannot be renamed while an `example` reads it.
