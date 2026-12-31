# sound

Sounds, music and voices, and where they are heard from.

```orion
edit s = new_speakers()
_ = play_at(edit s, struck(stone(), vec3(1, 0.5, 0.5), 4), vec3(3, 0, 0))
_ = play(edit s, low_pass_by(noise_sound(1), within(drift(2, 0.5), 200, 900)), 0.3)

# In each turn of the game:
speak(edit s)
```

| | |
|---|---|
| [`sound`](docs/sound.md) | tones, blows, noise and filters, and where they are heard from |
| [`tune`](docs/tune.md) | sounds and music as text |
| [`ogg`](docs/ogg.md) | recordings in `.ogg` |
| [`mic`](docs/mic.md) | the microphone |
| [`voice`](docs/voice.md) | words read aloud |
| [`whisper`](docs/whisper.md) | speech to text, without a network |
| [`clatter`](docs/clatter.md) | what happens in physics is heard |
| [`thuds`](docs/thuds.md) | recorded footsteps and blows |
