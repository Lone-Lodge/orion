# discord

What one plays is shown to friends in Discord, and words and pictures go to a channel.

```orion
edit link = discord_link("123456789012345678")
show_playing(edit link, DiscordStatus{doing: "On the island", place: "Day 3", since: started, party: 1, room: 4})
close_discord(edit link)                              # when the game ends
```

- **The player does nothing.** If Discord runs on the computer it shows, and if not nothing happens.
- **`show_playing` can be called in every picture.** Only what is new is sent, and not more often than
  Discord takes.
- **The number** is given by Discord when the maker of the game makes an application, free, at
  <https://discord.com/developers/applications>. It is no secret. The application's name is what friends see.
- **Not in a page**: a page cannot reach Discord on the computer.

```orion
edit sending = post_to_channel(webhook, "Look what we built", picture)
```

- **A webhook** is an address that whoever owns a channel makes in its settings. Whoever has it can
  write there, so **it is a key**: let the player paste their own, keep it on their computer, and never
  put one in the game. `webhook_wrong` says what is wrong with one that was pasted.
- Nobody is called by `@everyone` or a name in the words.

| | |
|---|---|
| what is played | `discord_link` `show_playing` `close_discord` |
| to a channel | `post_to_channel` `webhook_wrong` |

Reading what is written in Discord needs a bot with a key and somewhere to run, and is left out.
Tried against a stand-in, never against Discord itself.
