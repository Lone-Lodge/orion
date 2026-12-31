# settings

What a game chooses of the engine, in one text file, and what the one who plays has changed
on top of it.

```
# game.config
title = "The bay"
screen:
    width = 1100
    height = 700
    mode = "borderless"            # window, borderless or full: the player can choose another
    size = 1.2                     # how large words and buttons are
    meter = true                   # shows how fast it goes
    display = 2                    # which screen, 1 for the one with the taskbar
    in_step = false                # V-sync off
    first = "menu"                 # the name and the menu at once, and the world is made ready behind them
    bright = 1.1                   # and contrast: 1 is as the game was made
    most = 60                      # pictures a second at most; left out, as many as the screen shows
picture:
    level = "medium"               # low, medium, high, epic or by_device
    glow = false                   # one thing otherwise than the level has it
    parts = {"plants": "low"}      # what `quality` in `render` is asked for: low, medium, high or epic
    edges = "taa"                  # how steps are taken off the edges: off, fxaa, msaa or taa; left out, what suits the device
    filtering = 16                 # how sharp the ground is that goes away from the eye, 1 to 16
    upscaler = "auto"              # who makes it sharp: auto, own, dlss or fsr
    detail = "quality"             # of how many pixels: auto, native, quality, balanced, performance, ultra
    between = true                 # pictures between those that are drawn, on Windows
    reflex = "on"                  # off, on or boost: less time from the hand to the screen, on NVIDIA's cards
sound:
    loud = 0.8                     # everything
    groups = {"music": 0.5, "steps": 0.9}
    headphones = false             # hears above and behind: for headphones, not for loudspeakers
    mono = false                   # both ears get all there is
    reads = false                  # a voice reads the menus
    away = false                   # quiet while another window is used
steering:
    keys = {"jump": ["space", "south"], "ahead": ["w", "up"]}
    mouse = 1.5                    # turns the view half as fast again
    up_is_down = false
    stays = true                   # "fast" is pressed once, and not held
    thumbs = false                 # nobody goes anywhere: no thumb stick on a phone
    touch = true                   # made for fingers as well: a thumb stick, round buttons, and prompts to press. Else a finger is a mouse
opening:                           # what comes before the menu, see `loading`
    marks = ["My studio", "orion"] # names in turn, with `marks/My studio.png` and `marks/My studio.tune` when they are there
    asks = ["language", "loud"]    # settings that are asked the very first time
    waits = true                   # the game's name over the world until a key is pressed
own = {"eased shake": "0.5"}       # how much of shake, flash and pad, from 0 to 1
language = "sv"
```

```orion
made = embed "game.config" as Settings

play_game(title: "The bay", ..., settings: made)          # or `show_by(made, start, frame)`
render = render_by(made)                             # in place of `new_render`
set_speakers(edit g.speakers, made)
set_steering(edit g.steering, actions, made)
```

- **Nothing has to be said.** What is left out is as the engine has it, so a new game has
  an empty file or none.
- **A word that is wrong does not build**, and the error names the line: ``game.config:3:12 - a
  `OnScreen` has no `widht` (there is `width`, `height`, `fills`)``. An action or a key
  that does not exist is told when the game starts, and `wrong_in(made, actions) is []` is a
  good line in a test.
- **What is off costs nothing.** What `picture` switches off, the switches of `Effort` in
  [`render`](../../render/docs/render.md), is neither drawn nor given room on the card. A group of sounds at 0 is not made at all. An orb that the
  game never calls is not in the program to begin with, so there is no switch for it.
- **While you work on it**, `orbit run` puts a changed file in the running game.

## What the one who plays has changed

is a `Settings` of its own, where all is `none` but what they have touched. So a game that is
handed out anew may have other settings, and theirs still hold.

```orion
edit mine = no_settings()
choose load_game("Bay/settings", no_settings(), []):
    ok(kept) then mine = kept
    error(_why) then mine = no_settings()        # the first time there is none

now = settings_over(mine, made)
```

When something is changed in a menu: change `mine`, `save_game("Bay/settings", mine)`, and call
`set_screen`, `set_render`, `set_speakers` and `set_steering` again with the two together. They may be called as
often as one likes: each begins from what the engine has.

| | |
|---|---|
| types | `Settings` `OnScreen` `Drawn` `Heard` `Steered` `OpeningSaid` |
| put together | `no_settings` `settings_over` |
| read | `much_wanted` `opening_said` `screen_of` `size_said` `picture_said` `effort_of` `sound_of` `steering_of` |
| put to use | `show_by` `set_screen` `render_by` `set_render` `set_help` `set_speakers` `set_steering` `set_comfort` |
| is it right | `wrong_in` |

`engine` does this for its games. `own` is what they have changed of what the game and its orbs bring themselves, by name: `{"comfort.shake": "0.5"}`.

## Good to know

- A key somebody chose before the game gave it to something newer goes back to what the game says, and the log tells of it.
- `ahead`, `back`, `left`, `right` and `fast` are the keys that go; all other names are the
  actions of the game.
- In a page the whole screen is taken when somebody presses the next time: a browser allows it
  only then. The size of the window is for the page to say.
- `language` and `spoken` are only held here, for the orb that has the words.
