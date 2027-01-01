# toolbelt

The tools come in a ring round the mouse when Space is pressed, and are gone again when one is chosen. Nothing lies over the
picture while one builds.

```orion
edit belt = new_toolbelt([
    ToolKind{name: "Hand", sign: tool_sign("pull"), paint: vec3(0.87, 0.83, 0.73), tools: [ToolSign{name: "Pull", sign: tool_sign("pull")}]},
    ToolKind{name: "Build", sign: tool_sign("house"), paint: vec3(0.84, 0.5, 0.36), tools: [ToolSign{name: "Wall", sign: tool_sign("wall")}, ToolSign{name: "House", sign: tool_sign("house")}]}], "Pull")
# First of all in a step. The game goes on with the window that is left.
s = belt_turn(edit belt, turn.screen, hand_is_empty)
choose belt.chose:
    some(name) then take_up(name)
    none then _ = 0
# Among the parts that `screen` of `ui` shows:
belt_shown(belt, s)
```

- **It is a constellation.** Kinds stand round the hand with a line to each, and the tools of the one that is pointed at grow out of that one. It is the way from
  the middle that points, so nothing has to be hit, and each stands in the same place every time. A kind with a single tool is chosen at once.
- **However many say something, the signs keep their size.** A window has room for twelve kinds at the most, and fewer in a small one. With more, those with the fewest tools
  stand together under More. `belt_kind(belt)` is what the tool under the hand belongs to, there as well.
- **Or write.** While it is open what is written is looked for among all its tools, and Enter takes the best. `finds: (wanted) -> [BeltFound{..}]` of `belt_turn` answers with more that is not in the ring, which comes in `took`.
- **Press Space, point, press.** Or hold Space, point and let go. Space again, Escape or a press beside it shuts it.
- **A finger that rests is Space**, when the hand holds nothing: `may_rest`. Then the ring is
  larger.
- **The game gets nothing of the mouse while it is open**: `belt_turn` answers with what is left of the window.
- **What can be done with a thing** is a ring too: a `Toolbelt` of its own with `open_ring(edit ring, at, time)` where the thing was
  pressed. It leaves the game all of the mouse but a press on one of its own, and shuts when the hand goes away. A press in the middle is the thing's.
- `tool_sign` of the orb `ui` has a picture for each word a tool is called by. Any outline goes, as `icon` in `ui` takes it: `"24 M2,2H22V22H2Z"`. `"#a05a3c"` is a round of that colour.

| | |
|---|---|
| what there is to choose | `ToolKind` `ToolSign`, whose `key` is what does the same without the ring, and `picture_sign(name, sheet)` for a sign that is a picture; `sign_or(name, other)` is that sign, or `other` until there is one |
| a sign by itself | `sign_part` |
| each step | `Toolbelt` `new_toolbelt` `belt_turn` `open_ring` `belt_kind` |
| each picture | `belt_shown`; `belt_place` says where it is, and `star_line` is a line as those in it |
| what a key does just now, and with `touch = true` a button for fingers | `key_hint("Ctrl", "Draw over")` |
