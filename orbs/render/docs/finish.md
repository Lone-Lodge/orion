# finish

What is done with the whole picture last: sharper, a little grain, darker corners, colours that part at the edges.

```orion
finish_with(PictureFinish{sharper: 0.5, grain: 0.2})
```

It comes after the anti-aliasing and the motion blur, and before the words and buttons, which are left as they are. `PictureFinish{}` leaves
the picture as it is and costs nothing. Sharpening never makes a pixel lighter or darker than the ones beside it, so there are no white
specks between leaves. On a screen that is brighter than white nothing of it is done.

Every game made with `engine` has it under Settings, Picture, Post-processing, and whoever plays chooses. `want_blur` in `render` is for
who would rather have all of the picture sharp, and `show_brighter` has how strong its colours are.
