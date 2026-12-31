# steam

The Steam that runs on the player's computer: who plays, friends, rooms and invitations, Steam's
own net between players, achievements, leaderboards, and files in the cloud.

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

- **A game runs as usual without Steam.** Then `steam.why` says what is missing, and everything
  here does nothing. So it is on a phone and in a page too.
- **Nothing waits.** What is asked for comes later, as news.
- **Only a game that uses it has it in.**

## To play together

```orion
open_steam_room(edit steam, 4)               # whoever begins; `went_in` tells when it is there
ask_to_steam_room(steam)                     # Steam's own window asks which friends
...
carry_by_steam(steam, edit game)             # then `play_on`, as with a wire
```

[`players`](../../multiplayer/docs/players.md) does the rest: whoever opened the room has `host_game`, and the others
`join_game`. The letters go through Steam's own net, so no ports have to be opened, no code is
needed, and there is no server to pay for. Only those in the room are let through.

The door is `by_asking`, `by_friends` or `by_all`, and `find_steam_rooms` looks through the last kind.
When a friend says yes to an invitation the game is told `asked_in`, also when Steam had to start
it first. If whoever opened the room leaves, the game is over for the others.

## What it takes

1. **Valve's library**, which is theirs and is not in this repo. Take the
   [Steamworks SDK](https://partner.steamgames.com/doc/sdk), 1.61 or later, and set `ORION_STEAM` to
   its folder. `orbit package` then lays the library beside the game, as Valve's terms allow.
2. **Steam running**, signed in.
3. **A number for the game.** 480 is Valve's own example, for trying. A number of one's own comes
   with the fee for putting a game on Steam. Achievements, counts, the cloud and the workshop are set up under it
   on Valve's pages; until then Steam knows none of them.

| | |
|---|---|
| Steam | `open_steam` `steam_news` `close_steam` `no_steam` |
| people | `steam_friends` `steam_name` |
| rooms | `open_steam_room` `enter_steam_room` `leave_steam_room` `find_steam_rooms` `ask_to_steam_room` `shut_steam_room` `steam_room` `steam_word` `set_steam_word` |
| play | `carry_by_steam` `take_steam_letters` `send_steam_letter` |
| earned | `earn_on_steam` `earned_on_steam` `unearn_on_steam` `steam_count` `count_on_steam` |
| leaderboards | `score_on_steam` `read_steam_board` |
| workshop | `steam_mods` `want_on_steam` `fetch_on_steam` `see_on_steam` `share_on_steam` `sharing_part`: with mods it is [`workshop`](workshop.md) that does it |
| cloud | `keep_on_steam` `kept_on_steam` `is_on_steam` `drop_from_steam` |

## Watch out for

- **What has been tried against Steam itself:** on Windows with SDK 1.65, that it answers, who plays, how
  many friends there are, and that a room opens. All the rest has only met the stand-in of
  `tools/steam_test.sh`, `tests/steam/stand_in.c`, and its names and layouts are those of Valve's headers.
- **An id is a whole number of 64 bits.** `as number` loses the end of one that is read from text.
- **Steam's window over the game** needs Steam to have started the game, or to have been there before it.
- `keep_on_steam` may say no: the player can turn the cloud off. Keep the file on the computer too.
