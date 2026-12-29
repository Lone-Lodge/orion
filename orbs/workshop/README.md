# workshop

What players make and share through Steam: [`mods`](../mods) and [`steam`](../steam) put together. Whoever subscribes to something
has it in the game while it goes on, and whoever has made something shares it from inside the game.

```orion
edit steam = open_steam(480)
edit mods = mods_of("Glade")
take_subscribed(edit mods, steam)

# once a picture
loop it in steam_news(edit steam):
    if workshop_news(edit mods, steam, it): read_files_again()

# when the player presses Share, with `terms_of_sharing` beside the button
why = share_mod(edit steam, "Glade", "my castle", facts_of("My castle", by: steam.name), {"castles/mine.castle": castle}, picture: png)
```

- **What comes from others is a mod like any other**: it can be switched off and moved, and holds nothing that runs.
- **Shared again it is the same one that is changed**, by the name it has here, and all who subscribe get the new one.
  What its maker has written on Steam's own page is left when nothing is said.
- **The news say how it went**: `shared(id, has_to_agree)` or `not_shared(id, why)`. Until the maker has agreed to the workshop's terms,
  on the page that `see_on_steam(steam, id)` opens, nobody else sees it.
- **Without Steam** nothing comes, and `share_mod` says why.

| | |
|---|---|
| from others | `take_subscribed` `workshop_news` |
| to others | `share_mod` `shared_number` `terms_of_sharing` |

## Watch out for

- **Steam itself has not been tried**, only the stand-in of `tools/steam_test.sh`. The game needs a number of its own, where the
  workshop is opened on Valve's pages ("Enable ISteamUGC for file transfer") and the cloud has room for the pictures.
- A picture is less than 1 MB.
