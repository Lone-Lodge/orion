# code_tool

The game's code beside the game. A tool on the desk of [`editor`](editor.md), called **Code**: open a file, write in it, and see
the game go on with it when it is saved.

A game on [`engine`](../../engine/docs/engine.md) has it by itself while it runs under `orbit run`. It is found with F2, `Show Code`, or as **Code** in the ring round a thing.

- **Make Code large** is the button at the right end of its tab: the code has most of the window and the picture goes on beside it. The same button makes it as it was. Every tool has it.
- **At the foot** stands whether anything is wrong, what is known of the name one is at, which line and column it is, and how many files are not saved. A file that is not saved has a dot in its tab.
- **Press a thing in the picture** and the code stands at the line that makes it: what the game does with its parts first, otherwise its
  place in the scene. All the places stand in a row above the code, to go to with a press, and **+ Code** is there too. A part of a `.ui` file has its line too.
- **What is wrong** stands at the end of the line it is on, a moment after the last key and before anything is saved. The one where one
  stands, or the first there is, is told at the foot too, those in other files as well. When it is certain how one is mended there is a button for it, and **Ctrl .** does the same.
- **Ctrl S** lays the code out as `orbit fmt` does and saves it, and the game goes on with what is new. What is written and not saved, where one stands and the steps back go along.
- **New code for** a thing makes a small file that works at once, the `use` for it, and the line on the thing in the scene. What is loose is thrown up
  now and then, anything else sways. Change it from there.
- **Stand on a line** and the things in the picture that it is about are marked: a component and its systems all that have it, a line in the scene its thing.
- **The files of the game** stand to the left, and those that are open as tabs above the code. `+` makes a file; the right button on one
  renames or deletes it, and the `use` lines follow. The magnifying glass finds a file by its name, those of the orbs too: they can only be read.
- **Hold Ctrl and pull a number** to the side, and it changes as you pull, and the game with it: in the scene that is open and in the
  game's own code. One that you type is seen as soon as you rest. Nothing is built for that, and the file is saved when you let go. What
  is not seen until the new version is there is a count, a place in a list, and what is reckoned once when the game begins. Ctrl Z takes the whole pull back.
- **How long it takes** stands to the right of each system and each `measure`, in milliseconds of a picture. It is orange from 1 ms.
- **Why?** is there when something is chosen that the game has changed. It tells, for each thing it has, which system changed it last, when, and what
  it was before. Press a row, and you stand on the line that did it.
- **Replay** plays the last ten seconds again and again, with what the hands did in them. Change a number, the code or the scene meanwhile,
  and it is seen in that very moment, also by a new version of the code. The way of the chosen thing as it went at first is faint, and as it
  goes now it is white. Press it again and the game is where it was. The ten seconds are kept only under `orbit run`.
- **Stop when** takes something like `at.y < 0` or `star is 0` about the chosen thing, and Enter. In the very step it becomes so the game stands
  still, the line that made it so comes up, and it says which system it was and what the value was before. It works with the editor shut too,
  and together with Replay.
- **Ahead** draws where the chosen thing will go in the next four seconds, as if nobody did anything: the game is a value, so a copy of it
  is played on while yours stays where it is. Pull a number in the code and the line follows. It takes at most 3 ms of a picture, and nothing
  when it is off.
- **Goal** takes what is to be so about the chosen thing in the next four seconds: `at.y < 3` (never above), `at.y > 1`, `at.y is 4` (comes as far as that), or
  with a time, `at.x > 2 at 1.5 s`. Enter, and the game is gone through with other numbers in the systems that move it, until it is so. The least change is made at
  once and its line comes up; the others stand beside it. **Keep it** saves, **As before** has the code as it was.
- **Pull the way.** With Ahead on, take hold of the line in the game and pull it where you want it: the game rests while you hold it, and the numbers in the code
  follow, as few of them as can do it. Keep it or have it as before, in the same row.
- **What is other** than when the game was started has a stroke beside its lines, and its file a lighter sign in the tree. Stand there and it is told
  how the lines were; **Take back** writes them so again.
- **Ctrl F** while you write looks for words in all the files of the game, and for files by their names. **In all files** writes something else
  instead, the same large and small letters only.
- **While you write** the names that may be meant stand under the caret with what is said of them: the game's own, those of the orbs the file
  uses, and words in the file. In a scene they are what a thing can have. The arrows choose and Enter takes what is chosen, Tab takes the first at once, Esc puts them away.
- **Ctrl D** marks the word one stands in, and then the next place where the same is written: one writes in all of them at once. Ctrl Shift D takes them
  all, and Esc leaves the others.
- **Stand on a name** and it is told at the foot: its line, the remark above it and where it is made. **Ctrl G** or Ctrl and a press goes there,
  **Alt Left** or Ctrl and minus goes back, and **Ctrl U** lists where it is used in the game.
- **Ctrl R** gives the name one stands on another, wherever it is meant: in the code, in the scenes and on the screen. A name within a function
  stays there. The compiler is asked first, and no file is touched when something would be wrong; words in texts are left, and it says where.
- **Take it back** undoes the last new, renamed or deleted file, the last words written anew in all files, or the last new name, with all the lines that went with it. It is refused when they have been written in since.
- **Ask an AI** with the star beside Save: say what you want, and what is chosen, where its code stands and what you have marked go along. What it
  wants to write is tried by the compiler and then shown before and after, in all the files it touches. **Yes** writes it and the game goes on with it,
  **No** leaves every file as it was, and **Take it back** undoes the whole of it at once. Nothing is written before a yes.
  **Try it** is the yes one can think about: the change goes in while the last ten seconds are played again, faint as it was and white with it.
  Then **Keep it**, or **Put it back** and every file is as before.
- When somebody else, as an AI, writes in a file that is open, it is shown as it became. When one has written in it oneself, both are kept until one presses **Take theirs** or saves.

Tab and Shift Tab move lines in and out, and Ctrl / makes remarks of them (Ctrl and the apostrophe where the slash needs Shift). With Ctrl a key is what it writes on your own keyboard. The field itself is `code_field` in [`ui`](../../ui/docs/ui.md).

A game that does not run on `engine` puts `code_tool(live)` among its tools.
