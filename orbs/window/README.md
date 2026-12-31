# window

A window, the same on every system and in a page.

```orion
if held(s, "w"): forward()
if pressed(s, "space"): jump()
shaken = 0.4 * eased("shake")                        # 0 for who has turned it off
```

| | |
|---|---|
| [`window`](docs/window.md) | the window, its keys, mouse and fingers |
| [`gentle`](docs/gentle.md) | less shaking and flashing for who asks for it |
| [`app`](docs/app.md) | a program of the desktop whose window shows a page |
