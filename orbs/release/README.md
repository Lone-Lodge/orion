# release

What a game still needs before it is sold on Steam, put on an Xbox, or passes Steam Deck — one list that both the check and the docs page are made from, so nobody keeps a second copy by hand.

```sh
orbit check --release      # says which rules this game meets, and how to meet the rest
```

Each rule says where it comes from (Steam, Steam Deck, Xbox, PS5, or all), what a game must do, and how. Who meets it is one of three:

| | |
|---|---|
| the engine | every game on the engine gets it with no code of its own (crash reports, hidden file names, pause on focus loss) |
| the game | the game's own code or content must do it (plays offline, full play from the pad) |
| the store | done on the store page, not in the build (the content and AI survey, a store page) |

Sony's TRC is behind a developer agreement and cannot be read without it, so only that one rule is named.

## The list

`release_rules()` is the whole list, in [`lib.or`](lib.or). `release_page()` turns it into the Markdown of the docs page, so the page and the check never drift. Add a rule by adding one `ReleaseRule` to the list; it shows up in the check and the page at once.

## The files

[`ship`](docs/ship.md) makes the packages a finished program is handed over in, for Windows, Mac, Linux, Android and the web. `orbit package` puts them together.
