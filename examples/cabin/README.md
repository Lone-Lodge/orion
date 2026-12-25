# Cameras in a cabin

A cabin in the snow at night, and somebody who walks about in it with a lantern, seen
through every camera of the orb [`camera`](../../orbs/camera): the eyes, from behind, over
the shoulder, from above, cameras in the rooms that choose themselves, and a film in nine
cuts. `cabin.or` is the whole of it; the page adds the buttons and the lines that are said.

```sh
orbit run examples/cabin/cabin.or               # in a window: 1 to 6, W A S D, the mouse, R
orbit web examples/cabin/cabin.or
python3 -m http.server -d examples/cabin 8100   # http://localhost:8100
```

A phone can be the camera, by how it is turned. In its own page it holds whichever camera
is chosen. With the page open on a computer too, where the page is shown in a place that
joins those who have it open, the phone holds the camera of the computer. What is recorded
starts the film again and keeps how the camera was held, and then the film is shown so.
