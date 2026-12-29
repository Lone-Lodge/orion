# The launcher

```sh
orbit launch              # your projects, new ones, and the examples
orbit launch ~/games      # that folder too, from now on
```

Written in Orion with the engine's own menus. A button gives the same command as you would write in a
terminal, so there is nothing here that cannot be done without it:

| | |
|---|---|
| Open | `orbit run` |
| the phone | `orbit phone`: scan the code with a phone on the same wifi. The page follows the code |
| New project | `orbit new`, from the template you choose |
| Open project | `orbit launch folder` |

| Page | |
|---|---|
| Projects | yours, the one opened last first. The button in the search field gives another order, or one kind |
| A project's orbs | `orbit orbs`, `orbit add water`, `orbit remove water` |
| Templates | what a new project begins from, and the examples |
| Engine | which version this is, and what is new in it |
| Docs | what there is to read, opened in the browser |
| Settings | the folders with projects, and how large everything is |

A project is a folder with `Orbit.toml` and `src/main.or`, or with a program of its own name:
`boat/boat.or`. Its picture is `card.jpg` beside it, 800 x 450, of which the middle is shown. `title` and `kind`
in `Orbit.toml` are what the card says:

```toml
title = "Last Ferry"
kind = "Puzzle Game"      # without it: 3D Game, 2D Game, App or Program, by the orbs that are used
```

The phone needs no app and no account. It warns once of a certificate it does not know, since the
computer made it itself: choose Advanced, and go on. Windows asks once if Orion may be reached from the network.
The address holds a word that only the code shows, and nobody else on the network gets anything.

It is built the first time to `dist/launcher/launcher.exe`, which can be started by itself after that. What it
remembers lies in `~/.orion/launcher`. The letters of the word mark are outlines from Raleway, under the
[SIL Open Font License](https://openfontlicense.org).
