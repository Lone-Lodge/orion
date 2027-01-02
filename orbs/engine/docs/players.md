# players

A thousand play the game by themselves while you do something else, and you see in the world what came of it.

In the editor, press Space or F2 and take *Let players try it*. It works in a game of components in space, with somebody who has `player = 1`.

- Dusk falls, and sparks run where they ran: the first 160 are seen.
- A red star is where they fell, a yellow one where they got stuck. The more, the larger.
- A ring is round what nobody came to.

Press a star, and the game goes back to four seconds before it happened to the first of them. You see it happen, with that one's hands, and then the
hands are yours. *Back to my game* is where you were, and *Copy this moment* gives it to somebody else: see [`moment`](moment.md).

They play the scene as it is in the editor, and the code as it was when they began. When the scene is another, the button says so.

## How they play

Each knows where the things in the scene are, goes to one after another, leaps over what it can leap over, and tries
what else there is to do. Some run and some walk, and a few do not look where they go. The same number plays in the same way each time, which is how one
can go back to what happened.

They play in the same program, started once for each core but two, without a window. So a game in a page has no such tool.

## Without the editor

```sh
build/start_cli.exe players 0 1 100 60 build/players
```

The first of one, of a hundred players, for sixty seconds each. It answers in text, what happened to most of them first.
