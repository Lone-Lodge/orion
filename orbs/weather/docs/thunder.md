# thunder

The weather of [`weather`](weather.md) to be heard: rain, wind in gusts, and
thunder that comes as long after the flash as sound takes. It is made with [`sound`](../../sound/docs/sound.md), or recorded
if the game says so: `new_voices(edit ears, rain: some(wild_rain()), wind: some(wild_wind()), claps: claps())` takes them from
the pack [`nature_sounds`](../../../packs/nature_sounds).

```orion
edit ears = new_speakers()
edit voices = new_voices(edit ears)

# in every picture, where `hits` is what `weather_on` has answered since the last one
hear_weather(edit voices, edit ears, sky, hits)
speak(edit ears)
```

All of it is played in the group `weather`, so `groups = {"weather": 1}` under `sound:` in `game.config` gives
whoever plays a slider for it.

`thunder(seed)` is one clap of its own, another for each number, to be played where you like.
Falling snow makes the wind quieter, and a sandstorm hisses.

**Rain sounds of what it falls on.** `hear_rain_on(edit voices, edit ears, sky, roofs)` in every picture lets the nearest
of the `Roof`s be heard from where they are: metal rings, planks knock, cloth thuds, leaves rustle and water plops.

```orion
hear_rain_on(edit voices, edit ears, sky, [Roof{what: "metal", at: vec3(5, 3, 0), size: vec3(4, 0.1, 3)}])
```

`patter(material, seed)` is that sound alone. **Steps too:** `footstep(underfoot(patch_at(land, foot), sky, "grass"))` splashes
in a puddle, creaks in snow and rustles in dry leaves.
