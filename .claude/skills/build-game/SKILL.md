---
name: build-game
description: Build or change a game on Orion Engine - components, systems, scenes, screens, figures, sound, effects - and find the orb that already does it. Use when making anything in games/, examples/, kits/ or templates/, when a game in another repository uses Orion, or when the user says "add a feature to the game", "make a level", "new enemy", "gör ett spel", "lägg till i spelet", "ny fiende", "bygg en bana".
---

`write-orion` has the language. This is how a game is put together and where each thing is said.

## Steps
1. Begin from what is there: `orbit new name` (`3d`, `2d`, `adventure`, `windowless`), or read the game's own files.
2. Read `docs/ENGINE.md`, "A game is components and systems", before the first system. Then only the page of the orb you need, below.
3. `orbit map <words>` before writing anything general: with some 70 orbs it is probably there.
4. Say it where it can be changed without code when it can: a thing in `scenes/*.scene`, the screen in `ui/*.ui`, numbers in
   `.data`, `.rules`, `.goods`, `.quests`, `.talks`, `.minds`, `.effects`, `.tune`. Code is for what those cannot say.
5. `orbit check` (20 s for a small game), then `orbit test`. A rule of the game gets a `define test_`, played without a window.
6. Look at it: `see-game`. A game that builds and passes may still show nothing.

## Where it is said
| what | where to read |
|---|---|
| systems, events, modes, settings, `stops()`, the folder of a game | `docs/ENGINE.md` |
| what a thing in a scene can have | `orbs/engine/docs/engine.md`, "What stands in a scene" |
| HUD, menus, bags, signs over things | `orbs/ui/docs/ui.md`; the start and the opening: `loading.md`, `overture.md` beside it |
| who one steers, ground, doors | `orbs/character/docs/adventure.md` |
| blows, parries, abilities, talents | `orbs/combat/docs/swordplay.md`, `ability.md`, `talents.md` |
| minds, ways to go, crowds | `orbs/ai/docs/mind.md`, `path.md`, `throng.md` |
| models and movements from Blender | `orbs/models/docs/glb.md`, `orbs/motion/docs/movebook.md` |
| bodies, faces, hair | `orbs/people/docs/` |
| light, materials, a look of your own | `orbs/render/docs/render.md`, `orbs/materials/README.md`, `orbs/gpu/docs/shader.md` |
| fire, smoke, magic | `orbs/effects/docs/effects.md`, and `vfx.md` for the words of a recipe |
| land, woods, water, weather | `orbs/terrain/docs/`, `orbs/foliage/docs/`, `orbs/water/docs/`, `orbs/weather/docs/`, and the kits |
| sounds, music, the mix | `orbs/sound/docs/sound.md`, `tune.md`, `orbs/editor/docs/mixer.md` |
| a saved game that a new version opens | `orbs/save/README.md` |
| the finished files | `orbs/release/docs/ship.md` |

A whole game to copy from: `examples/first` (small), `examples/showcase` (most parts), `games/darkwood` (large).

## Gotchas
- Retired or guessed field names compile nowhere: take them from the page, not from another engine.
- A system changes its own thing only. What happens to another is an event, `send(edit world, Hit{to: wolf})`.
- What changes while one plays lies in components and singletons. What lies elsewhere is neither saved nor taken back in time.
- All files of a game are one project, and a file may not have the name of an orb.
- New things are spawned from a thing in the scene with `hidden = true`.
- Work by others needs its licence: a file named `LICENSE` or `NOTICE` beside it goes into `licences.txt` by itself.
- This repository is public. Nothing from a private game, and no art that is not ours to give away, goes in here.
- What a game needs and the engine lacks is made general and put in an orb, in a pull request of its own (`send-change`).
