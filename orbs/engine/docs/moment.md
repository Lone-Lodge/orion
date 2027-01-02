# moment

Press F8 when something looks wrong, and the last ten seconds lie on the clipboard. Whoever pastes them in the same game stands in the same place and sees
them once more, step for step.

- **Keep one**: F8, *Copy moment* in the menu, or *Copy this moment* in the editor's ring and search. Write what is wrong in the line that comes, and the words go along.
- **Open one**: Ctrl V in the game. Drag back and forth in it, *Play from here*, or *Back to my game*, which is as you left it.
- **A game that stopped** has such a moment too: *Copy the fault* in the menu the next time it starts, and *Copy what stopped the game* in the editor.
- **The thousand players**: press a star, and then *Copy this moment*.

The text is some 10,000 to 30,000 letters, for it leaves out what everybody has who has the same game. The whole of it lies as a file as well, in the folder
of saved games under `<the game> moments`, and that one opens in other versions too.

## Without a window

```sh
build/start_cli.exe moment what_i_got.txt              # what was pressed, and whether it goes the same way here
build/start_cli.exe moment what_i_got.txt build/seen   # and a picture of each second
```

A game that stopped stops again, and says at which line.

## Watch out for

- The same version of the game goes the same way. From another it says so, and is as near as it comes.
- What a system fetches from elsewhere, as a file, the clock or the net, is not in it. When it went another way than where it was played, it says that.
- The whole game is in it, also names that a player has written. What was typed is not.
- A game that is played from a moment is never saved over your own.

What a program with a loop of its own has to ask of it stands first in [`moment.or`](../moment.or).
