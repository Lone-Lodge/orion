# mcp

Claude and other AI tools in the game that runs on this computer, over the
[Model Context Protocol](https://modelcontextprotocol.io). You watch the window, and see each change as it is made.

Claude Code, once, in any folder:

```
claude mcp add --scope user orion -- orbit mcp
```

The Claude app and others that have a file of settings:

```json
{ "mcpServers": { "orion": { "command": "orbit", "args": ["mcp"] } } }
```

`orbit` has to be found by the one who starts it: write where it lies in full if it is not. `orbit mcp 4178` is for a game at another port.

| the tool | |
|---|---|
| `start` | a game, in a window. One that runs already is left as it is, and it goes on when the AI is gone |
| `state` `things` `see` | how it is, in words |
| `picture` | what it shows, also from above, from the side, or at a thing |
| `watch` | films it for some seconds, and says what leaps, jerks and stands still: [`film`](../../images/docs/film.md) |
| `change` `add` `remove` `undo` | the scene's file, and so the game |
| `files` `read` `write` | the texts beside the scene: what is on the screen, quests, talks, goods, minds and rules, and how each sort is written |
| `time` | stop, go on, some steps forward or back |
| `dials` | what can be turned |
| `ask` | all the rest of what [`orbit ask`](live_link.md) knows, and what the game itself answers |

Code is not changed here: an AI writes in the files with its own tools, and under `orbit run` the game takes the new version over. `state`
says what is wrong if it does not build.

It is only questions to [`live_link`](live_link.md), so nothing of it is in a game that is handed to others, and nobody but this computer
can ask. A picture is made smaller until it can be sent, at most 1200 pixels wide.

| | |
|---|---|
| for `orbit` | `mcp_serve(port, orbit)` answers what comes in until there is no more, `mcp_answer(edit desk, line)` one line, `McpDesk` |

In the game itself the button **Start Claude Code** under [Ask AI](../../editor/docs/helper.md) does all of this alone: `orbit run` starts `claude` and hands it each wish
(`claude.or`: `claude_wanted` `claude_wishes` `claude_told` in the game, `claude_turn` in `orbit run`).

It answers the version of the protocol from 2026-07-28, and those before it that begin with `initialize`.

## Watch out for

- **What is printed is the protocol.** Anything else on the way out breaks it.
- While a new version of the game takes over nobody answers for a moment. What was asked is asked again, for five seconds.
