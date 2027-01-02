# table_tool

The swords, foes and goods of a game in tables, changed while it runs. A tool on the desk of [`editor`](editor.md), called **Data**.

A game on [`engine`](../../engine/docs/engine.md) has it by itself. It is found with F2, `Data`.

- **A tab for each sort**, and how many there are. A sort is made with one line of code, `data Sword: harm: f32 = 10`: see
  [`data_files`](../../world/docs/data_files.md). The goods of `inventory` stand here as well.
- **Pull a number** and the game has it at once. Everything is written in the file, and Ctrl Z takes a whole pull back.
- **One that is like another** stands under it. What it says itself is bright, and what it has from the other is faint and follows
  when that one is changed. The arrow beside a bright value makes it as the other's again.
- **Press a heading** to sort by it, once more for the other way, and a third time for the tree.
- **Choose a row** to see where it is used: the things in the scene, which a press goes to, and the other rows. What nothing in the scene uses can
  be taken away there.
- **Try it** opens a scene where two fight by themselves, one with the row that is chosen: those in your scene who have one of these and a `mind`.
  Pull its harm meanwhile, or choose another row and press **Again**. Shut the tab `trial`, and the game stands as you left it.
- **Balance** lets all fight all, four times each, from both sides and from near and far. It is done on the cores that are free, and the game goes on
  meanwhile. The column **wins** fills up and can be sorted by. Under the table stands what beats all and what nobody would pick, and for a chosen row
  whom it beats and loses to. Change a number, and those it is about fight again by themselves. A fight that is not over in half a minute is a draw.
- **Ask AI** under the table takes a wish, as `ten swords for a winter boss`. What the AI offers comes as new rows in `offered.data` and fights all the
  others at once. Each waits for your **Yes**, which moves it to where the others stand, or **No**. The game has them while you make it, but is not built with them.
  The wish reaches an AI as every other one does: see `helper` in [`editor`](editor.md).
- **Rules** that stand in a row are named under the table. They are written in its file, and a row has those of the one it is like too.
- **Write a name** and press **New**: with a row chosen the new one is like it.

What the game cannot read is not written, and it says why above the table. In the values of a thing its sword is chosen among those there are.

Another orb has its files here when its `TextSort` says `is_table: true`. What `kinds` tells of them gives each column its own way to be changed; without it
that is guessed from what is written.
