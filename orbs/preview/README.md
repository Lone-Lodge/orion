# preview

A window in a tool where something is seen by itself while the game goes on: a surface on a ball, a fire that burns, a figure that
walks. A pull turns it, and the wheel brings it nearer.

```orion
type Wish: look_round

# In the tool's view, among its other parts:
preview("fire", in_studio(burning, at: vec3(0, 0.6, 0), far: 3), room.x, 220, look_round)

# When the tool hears `look_round`:
look_round then preview_did("fire", did)
```

- **What is seen** is a `Showing`. `in_studio` of the orb [`studio`](../studio/README.md) shows things of `render`, `still_picture(sheet)`
  a picture there is already, and `showing(draw)` whatever a function draws: it is given a `PreviewRoom` with the size in pixels, the eye
  and the time, and answers with a picture, or none as long as it is not ready.
- **Only what is on the desk is drawn.** A tool that is put away costs nothing, and its window is forgotten after three seconds.
- **To pull in what is seen**, a hand or a foot, ask `preview_hand(name, did)` first. It says where the hand is, the eye and the way out from
  it into the world, and whether it was just pressed. Leave `preview_did` out as long as the hand holds something, and the eye stands still.
- **Beside the ring**: `with_preview(deed, (w, on) -> Showing: ..)` of the orb [`editor`](../editor/README.md) shows a window while the deed is
  pointed at. It shrinks to as little as half its size where the picture has little room, so what is drawn asks `PreviewRoom` for its width
  and height each time.
- The engine calls `draw_previews` before the game's own picture. A program without the engine does it itself.

| | |
|---|---|
| what is seen | `Showing` `showing` `still_picture` `PreviewRoom` |
| the window | `preview` `preview_did` `PreviewHand` `preview_hand` |
| for what draws the game | `draw_previews` |
