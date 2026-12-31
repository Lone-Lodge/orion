# ui

All that is on the screen: menus, buttons, settings and what is seen while a game loads.

```orion
type Wish: play, quit

view: Part<Wish> = menu([button("Play", play), button("Quit", quit)])
loop did in ask(edit u, s, view):
    choose did.what:
        play then begin()
        quit then stop()
```

| | |
|---|---|
| [`ui`](docs/ui.md) | parts, how they are laid out, and what is pressed |
| [`widgets`](docs/widgets.md) | what most games show: bags, maps, bars, talk |
| [`controls`](docs/controls.md) | what tools show: tables, trees, tabs, dialogs |
| [`overture`](docs/overture.md) | the menu that lies over the game |
| [`settings`](docs/settings.md) | what a game chooses, and what the one who plays has changed |
| [`loading`](docs/loading.md) | what is seen until the first picture is ready |
| [`buttons`](docs/buttons.md) | menus are heard, and read aloud |
| [`typeface`](docs/typeface.md) | letters from TrueType files |
| [`icons`](docs/icons.md) | the pictures of the tools |
| [`ui_live`](docs/ui_live.md) | a saved `.ui` file is seen at once |
