# thunder

The weather of [`weather`](../weather/README.md) to be heard: rain, wind in gusts, and
thunder that comes as long after the flash as sound takes. Nothing is recorded; it is made
with [`sound`](../sound/README.md).

```orion
edit ears = new_speakers()
edit voices = new_voices(edit ears)

# in every picture, where `hits` is what `weather_on` has answered since the last one
hear_weather(edit voices, edit ears, sky, hits)
speak(edit ears)
```

`thunder(seed)` is one clap of its own, another for each number, to be played where you like.
Falling snow makes the wind quieter.
