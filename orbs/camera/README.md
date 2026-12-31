# camera

Eyes for games and films, and the pictures one takes with them.

```orion
edit c = new_camera()

# In each picture:
who = Filmed{at: feet, face: ahead, high: 1.62, speed: speed}
eye = from_behind(edit c, who, look.x, look.y, clear, s.step)
draw_scene(edit r, view(s, eye, day(9)), scene)
```

| | |
|---|---|
| [`camera`](docs/camera.md) | follows, films and shakes, as in a game or a film |
| [`film`](docs/film.md) | scenes on a timeline, as text |
| [`photo`](docs/photo.md) | a photo mode for any game |
| [`travel`](docs/travel.md) | things that go along a way drawn in the scene |
