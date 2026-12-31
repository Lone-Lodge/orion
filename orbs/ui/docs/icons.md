# icons

The pictures of the engine's tools. A tool says what it is for and gets the icon; nobody has to draw one.

```python
edit ui = new_ui(theme: tool_theme())
add_tool_icons(edit ui)
view = row([icon("undo", 16), icon("search", 16), icon("ask ai", 16)])
```

A tool in the editor needs not even that: `tool("Water", right_side, view, did)` has the icon of its name, and
`tool("Tide", right_side, view, did, sign: "water")` says which.

- Names are written in small letters with spaces: `"free camera"`, `"drop to ground"`. `all_tool_icons()` has them all.
- `icon_for("Land")` is `"terrain"`: other words lead to the same picture, and `""` says that there is none.
- `tool_sign("Land")` is the outline itself, for a `Ui` that has not been given the icons, as the tools at the hand in `toolbelt`.
- After `add_tool_icons` what `ui` draws by itself in lists, folds and fields (`"=more"`, `"=tick"`) is of the same hand.
- 16 in rows and panels, 20 to 24 in larger headers, 32 for a finger. Give each a `tip` or a word beside it.

| | |
|---|---|
| give them to a `Ui` | `add_tool_icons` |
| from a word | `icon_for` `tool_sign` `all_tool_icons` |

## The drawings

`library` is Orion's icon library as it was drawn, 96 of them, and `more` what it lacked: what one builds with, a pin, a chain, an open lock and two
arrows. Each is an SVG on a square of 24 with lines 1.7 thick. After a change, or a new one in `more`:

```sh
pip install skia-pathops
python3 -I tools/icons.py        # writes tools.icons
```
