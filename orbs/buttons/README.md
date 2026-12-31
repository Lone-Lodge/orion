# buttons

Menus and buttons are heard, through [`sound`](../sound/docs/sound.md): a tick where one points or steps with a pad, a click for a press, a step for
each notch of a slider that climbs with it, two tones for a switch, and air when a menu opens and shuts. The engine does it for every game, in a
group of sounds of its own, "buttons", which the player turns up and down in the settings.

```orion
hear_buttons(edit ears, seconds)      # once a picture, before `speak`
read_menus(edit ears, true, true)     # a voice reads what one comes to: "Sound. 80 %"
```

- **Other sounds** are a text as [buttons.tune](buttons.tune), given with `button_sounds(words)`. The names are `over`, `press`, `notch`, `on`, `off`,
  `opens` and `shuts`, and one that is left out is silent.
- **What a game does in its own way** it says with `hear_in_ui("press")` of [`ui`](../ui/README.md).
- **Read aloud** is a choice of the player, "Read the menus aloud". The voice is our own ([`voice`](../sound/docs/voice.md)) and reads Swedish and, when the last word is true, English: the engine
  follows the language of its menu. What it says is made on another core, so a long line does not hold up the picture.
- One sound at a time: what comes within 35 ms of the last is left out, and only the last thing that was done in a picture is heard.
