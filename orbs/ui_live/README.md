# ui_live

Under `orbit run` a `ui/*.ui` file that is saved is seen in the running game within a tenth of a second, when all that was changed
is plainly written: a text without braces, a number for a size, `true` or `false`, an edge, a tone or `vec4(...)` as a colour. Everything else in the file
is code, and comes with the next version of the program, as a changed `.or` does.

A game never calls this. The compiler (`orion_systems`) writes the calls, only for a program that is followed, so a finished game has none of it.

- `plain_sort(name, value)` is what sort of value it is when it can be taken so, or `""`. The compiler and the game ask the same.
- `ui_followed(path, source, parts)` looks at the file ten times a second and gives `parts` as they are. `source` is what the program was built from.
- `ui_text_now(path, line, was)`, `ui_size_now`, `ui_truth_now` are the value that stands at that line now, or `was`.
- `as_size(said)` is a number out of a text.
- `file_followed(folder, name, built)` is what a file beside the program says now, looked at ten times a second, or `built` when nothing is followed. `.rules`, `.minds`, `.goods`, `.quests` and `.talks` go through it.
