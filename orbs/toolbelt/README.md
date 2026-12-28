# toolbelt

The tools come where the mouse is when Space is pressed, and are gone again when one is chosen. Nothing lies over the
picture while one builds.

```orion
edit belt = new_toolbelt([
    ToolKind{name: "Hand", sign: building_sign("pull"), paint: vec3(0.87, 0.83, 0.73), tools: [ToolSign{name: "Pull", sign: building_sign("pull")}]},
    ToolKind{name: "Build", sign: building_sign("house"), paint: vec3(0.84, 0.5, 0.36), tools: [ToolSign{name: "Wall", sign: building_sign("wall")}, ToolSign{name: "House", sign: building_sign("house")}]}], "Pull")
# First of all in a step. The game goes on with the window that is left.
s = belt_turn(edit belt, turn.screen, hand_is_empty)
choose belt.chose:
    some(name) then take_up(name)
    none then _ = 0
# Among the parts that `screen` of `ui` shows:
belt_shown(belt, s)
```

- **Kinds stand in a row, the tools of one of them above it.** The kind one had last lies nearest the hand. A kind with a
  single tool is chosen at once.
- **Press Space, point, press.** Or hold Space, point and let go. Space again, Escape or a press beside it shuts it.
- **A finger that rests is Space**, when the hand holds nothing: `may_rest`. Then the row stands above the finger and is
  larger.
- **The game gets nothing of the mouse while it is open**: `belt_turn` answers with what is left of the window.
- `building_sign` has pictures for what one builds with. Any outline goes, as `icon` in `ui` takes it: `"24 M2,2H22V22H2Z"`.

| | |
|---|---|
| what there is to choose | `ToolKind` `ToolSign` `building_sign` `has_sign` |
| each step | `Toolbelt` `new_toolbelt` `belt_turn` |
| each picture | `belt_shown` |
| what a key does just now | `key_hint("Ctrl", "Draw over")` |
