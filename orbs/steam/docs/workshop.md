# workshop

Steam's workshop as a place where [`mods`](../../mods/docs/mods.md) come from and are shared. Whoever subscribes to something has it in the game while it
goes on, and whoever has made something shares it from inside the game.

```orion
shop = steam_workshop(480)
edit mods = mods_of("Glade")
edit told: list of ModNews = []

# once a picture
if hear_source(edit mods, shop, edit told): read_files_again()

# when the player presses Share, with `shop.terms` beside the button
why = share_mod(mods, shop, "my castle", facts_of("My castle"), {"castles/mine": castle}, picture: png)
```

- **What its maker has written on Steam's own page is left** when nothing is said, and so is who sees it.
- **Until its maker has agreed to the workshop's terms** nobody else sees it. `shop.see(item)` opens the page where that is done, and
  `shop.see(0)` all there is for the game.
- **Without Steam** nothing comes, and `shop.why()` says why.
- **A game that uses more of [`steam`](steam.md)** opens it itself, since there can be only one: `lend_steam(steam)` before
  `steam_workshop`, and then `tell_workshop(it)` for all in `steam_news`.

## Watch out for

- **Steam itself has not been tried**, only the stand-in of `tools/steam_test.sh`. The game needs a number of its own, where the
  workshop is opened on Valve's pages ("Enable ISteamUGC for file transfer") and the cloud has room for the pictures.
