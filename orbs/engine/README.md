# engine

The start of every game: `use engine` gives a window, a scene, steering, a menu, settings, sound, saving and the editor.

```orion
use engine

component spins: f32 = 1

system turn_them(all: Each<Has<Own>>): loop thing in all: thing.turn += thing.spins * 0.01
```

| | |
|---|---|
| [Orion Engine](../../docs/ENGINE.md) | a game of components, events and systems, which most games are |
| [`engine`](docs/engine.md) | what that stands on, for a game with a drawing of its own |
| [`play`](docs/play.md) | a window, a scene and sixty steps a second, and nothing more |
| [`travel`](docs/travel.md) | things that go along a way drawn in the scene |
| [`moment`](docs/moment.md) | the last seconds as a text, to send and to see again |
| [`filming`](docs/filming.md) | the last minute as a film, with cameras, slow motion and an .mp4 |
| [`players`](docs/players.md) | a thousand that play the game by themselves, and what came of it |
| [`effect_things`](../effects/docs/effects.md) | fire, smoke and sparks in a scene |
| [`plant_things`](../foliage/docs/garden.md) | plants in a scene |
