# code_tool

The game's code beside the game. A tool on the desk of [`editor`](editor.md), called **Code**: open a file, write in it, and see
the game go on with it when it is saved.

A game on [`engine`](../../engine/docs/engine.md) has it by itself while it runs under `orbit run`. It is found with F2, `Show Code`, or as **Code** in the ring round a thing.

- **Press a thing in the picture** and the code stands at the line that makes it: what the game does with its parts first, otherwise its
  place in the scene. All the places stand above the code, to go to with a press. A part of a `.ui` file has its line too.
- **What is wrong** stands at the end of the line it is on, a moment after the last key and before anything is saved. Faults in other files
  stand below.
- **Ctrl S** saves, and the game goes on with what is new. What is written and not saved, where one stands and the steps back go along.
- **The name of the file** opens the list of files. The game's own come first; those of the orbs are found by their name and can only be read.
- When somebody else, as an AI, writes in a file that is open, it is shown as it became. When one has written in it oneself, both are kept until one presses **Take theirs** or saves.

Tab and Shift Tab move lines in and out, and Ctrl / makes remarks of them. The field itself is `code_field` in [`ui`](../../ui/docs/ui.md).

A game that does not run on `engine` puts `code_tool(live)` among its tools.
