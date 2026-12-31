# voice

Written words read aloud by a voice that is worked out, and how the mouth stands at each moment.

```orion
use sound (recorded, play)
use sound

s = spoken("Hej! Vem är du?", a_talker())
_ = play(edit speakers, recorded(s.take))
shape_mouth(edit face, mouth_at(s, seconds))      # `face`, or your own figure
```

- **`spoken(words, talker, english: true)`** answers a `Speech`: the samples (`take`, a `Recording` for the orb
  [`sound`](sound.md)), how long it is, how the mouth stands sixty times a second, and when each word is said (`words`,
  with its place in the text, for subtitles that light up). Without `english` it reads Swedish.
- **`mouth_at(speech, seconds)`** is a `MouthShape`: `open`, `wide`, `round`, `shut` (m, b, p), `bite` (f, v) and `tongue`
  (l, n, th). Before and after it is `still_mouth`.
- **`heard_mouth(recording)`** is the same for a sound file, such as an actor's lines from `read_wav`: it listens for how
  loud it is and where in the sound the strength lies. It does not know the words, so m and p show only where it is quiet.
- **`read_along(words, recording, heard)`** is as exact as `spoken` for a recording when it is known where each word is in
  it, as services that make voices tell, and as one can write down by ear.
- **A `Talker`** is a voice: `pitch` in Hz, `throat` (0.85 is a shorter throat, as a woman's or a child's), `pace`, `lively` (how
  much the tone goes up and down), `breath`, `shake` and `loud`. `felt_voice` in [`face`](../../people/docs/face.md) bends one by what is felt.
- **`sounds_in(words)`** shows how it reads, and **`number_words(21)`** a number in words.

No recording of anybody is behind it, so it is nobody's voice. It sounds like a machine from the eighties: a source of
pulses and one of noise through filters set as a throat is. For a film with
actors, use `heard_mouth`.

## How well it reads

By rules for letters, 93 for Swedish and 148 for English, and a list of common words that break them. Names and loan words may go
wrong: spell them as they sound. A speech recogniser got 36 of 100 words of sixteen English
sentences right in the mean of four voices; `espeak-ng` got 11 with its ordinary voice and 63 with its
Klatt voice. Swedish has not been measured.

Three seconds of speech take about 140 ms to make, so make it before it is to be heard. The same words give the same
samples on every machine.
