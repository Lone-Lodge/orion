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

A tool writes in the file with these; the line is the one the running program knows (`ToldAt` in `ui`), and is found though lines were added since:

- `ui_values(path, line)` is what the part has, each a `UiValue` with `name`, `value` and `sort`, which is `""` for code. `ui_may_have(kind, outermost)` is what can plainly be said of such a part.
- `ui_write(path, line, name, value)` writes one of them, over the one that is there or as a new line, and `""` takes it away. The answer is the whole file as it was, for `ui_put_back(path, whole)`, and `""` when nothing was written. What was there is seen at once, what is new with the next version of the program.
- `ui_kinds()`, `ui_can_have(kind)`, `ui_edges()` and `ui_said(line)` are what a file can say, for the compiler and tools alike.
- `ui_but_plain(source)` is the file without its plain values: while it is the same, `orbit run` leaves the running program alone.
