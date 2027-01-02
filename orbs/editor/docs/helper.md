# helper

An AI that builds with you. A tool on the desk of [`editor`](editor.md), called **Ask AI**: write what you wish for,
and the scene changes while you watch.

A game on [`engine`](../../engine/docs/engine.md) has it by itself while it is worked on.

- **In a page that is shown in Claude** it is Claude that is asked, for whoever looks at the page: it asks for their leave the first time, and what it
  costs is theirs. The page has to be declared as one that may ask (`sample`), and with
  `sample: {images: true}` Claude sees the game as it is when the wish is made. Anywhere else the tool says that Claude is not there.
- **In a program** under `orbit run` there is a button, **Start Claude Code**. From then on it answers by itself until the game is closed or you
  press **Turn off**: your own Claude Code, with the account you are signed in to there, and no key. Nothing is started before the press, and the tool always
  says that it is on. It has the tools of [`orbit mcp`](../../live_link/docs/mcp.md) and no others, so it reaches the game and none of your other files.
- **Another AI on the same computer** is given the wish with all it needs to know by `orbit ask wish`, sees the game with `orbit ask picture`, changes the scene with
  `orbit ask add ..` and the others, and says with `orbit ask wished <words>` that it is done.

**F4 asks from the middle of the game**, without the editor. A small box opens at what you point at, time stands still while you write, and Return sends
it. "When I pull this, the gate over there opens", and then "slower": it is told what you point at, what is near and in the picture, and what
became another there in the last seconds. What it does and says is a few lines at the foot of the picture, that go away by themselves. When it wants to change the code it asks there too,
and Return is yes; when the new version runs, it goes on with what was left. In the open editor F4 is Ask AI at what you point at.

What is chosen is what "this" means in a wish. The AI is told the scene, what the game builds with, and the last three wishes.

It remembers what those did, line by line, and what you said of the code it proposed. So the next wish may be "a little more", "no, the other way" or
"the same on the left". **Goes on from** tells which wish it goes on from. It forgets when you choose something else than what the last one was about or made,
or press **Forget**.

It builds more than the scene: with `files`, `read` and `write` it writes what is on the screen (`ui/*.ui`) and the quests, talks, goods, minds,
rules and talents of the game, see [`live_link`](../../live_link/docs/live_link.md). That needs a program under `orbit run`, and not a page.

It may look, add, change, remove, write and turn dials, and nothing else: not agree to anything, save, or stop time. What it did stands
with a star in **Changes**, one by one, and **Put it all back** takes the whole wish back in one step, the files too, as undo does. A wish goes on when a new version of the code takes over.

A game that does not run on `engine` puts `helper_tool(live)` among its tools, and calls `helper_turn(edit live, about)` once a picture, where
`about()` tells in words what is true of the game.

| | |
|---|---|
| the tool | `helper_tool` `helper_turn` |
