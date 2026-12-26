# The launcher

```sh
orbit launch              # your projects, new ones, and the examples
orbit launch ~/games      # that folder too, from now on
```

Written in Orion with the engine's own menus. A button gives the same command as you would write in a
terminal, so there is nothing here that cannot be done without it:

| | |
|---|---|
| Start | `orbit run` |
| Phone | `orbit phone`: scan the code with a phone on the same wifi. The page follows the code |
| Create | `orbit new` |

A project is a folder with `Orbit.toml` and `src/main.or`, or with a program of its own name:
`boat/boat.or`. Its picture is `card.jpg` beside it, 800 x 450, and its line is the first sentence of the
program's first remark.

The phone needs no app and no account. It warns once of a certificate it does not know, since the
computer made it itself: choose Advanced, and go on. Windows asks once if Orion may be reached from the network.
The address holds a word that only the code shows, and nobody else on the network gets anything.

It is built the first time to `dist/launcher/launcher.exe`, which can be started by itself after that. What it
remembers lies in `~/.orion/launcher`.
