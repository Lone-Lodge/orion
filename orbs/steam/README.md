# steam

Steam: who plays, friends, rooms and the workshop.

```orion
edit steam = open_steam(480)

# once a picture
loop it in steam_news(edit steam):
    choose it:
        asked_in(room, _by) then enter_steam_room(edit steam, room)
        covered(is_covered) then paused = is_covered
        _ then _ = 0

earn_on_steam(edit steam, "FIRST_BOAT")      # as often as you like
close_steam(edit steam)                      # when the game ends
```

| | |
|---|---|
| [`steam`](docs/steam.md) | friends, rooms, achievements, leaderboards and the cloud |
| [`workshop`](docs/workshop.md) | mods that come from the workshop and are shared there |
