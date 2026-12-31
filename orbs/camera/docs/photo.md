# photo

A photo mode for any game in three dimensions. The world stands still, and one goes about in it with an eye of one's own:
pull to turn, walk with the keys or the left thumb, and press on what is to be sharp: a small frame lies round it, and the
sharpness glides there. One dial at a time stands under the picture: how near it is, how soft the rest is, how light, how the
picture leans, the hour of the day, and eight ways to colour it.

**With [`engine`](../../engine/docs/engine.md) there is nothing to do**: "Photo" is in the menu of every game, and "Take it" shares the picture
on a phone and saves it on a computer, without anything written over it.

In a program of one's own:

```orion
use camera
use render (eye_at)
use math

define main():
    edit p = new_photo()
    begin_photo(edit p, eye_at(vec3(0, 2, 6), vec3(0, 1, 0)))
    print_line("the eye is {photo_eye(p).from.z} metres off")
    end_photo(edit p)
```

- **`begin_photo`** starts where the game's eye is, and **`end_photo`** gives the game its own eye, sharpness and hour back.
  In between, all that `view` and `day` in [`render`](../../render/docs/render.md) say is as the photo wants it: a game need not know.
- **`photo_view`** is the panel, and what is done in it goes to **`photo_did`**. What `rest_of` in [`ui`](../../ui/docs/ui.md) leaves goes
  to **`photo_turn`**.
- **What is asked for comes gliding**: `Photo.asked` is where the dials stand, `Photo.now` what is seen.
- `take_photo` is for the program: read `screen_pixels()` before anything is drawn over the picture.

| | |
|---|---|
| a photo | `Photo` `new_photo` `begin_photo` `end_photo` |
| by hand | `photo_turn` `photo_eye` |
| the panel | `photo_view` `photo_did` `PhotoWish` `PhotoWords` `photo_words` |
| how it is set | `Setup` `photo_filters` |
