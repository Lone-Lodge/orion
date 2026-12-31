# streaming

Those who watch take part, and pictures of the game go out.

```orion
edit watching = viewers_of("twitch:somebody")        # or "tiktok", or pretend_viewers([..])

# once in every picture, before the steps
s = let_viewers_in(edit watching, s)

# in the step
loop v in viewers_in(s):
    choose v.did:
        said then vote = count_vote(vote, v)
        gave then rain_gold(v.who, v.many)
        _ then welcome(v.who)
```

| | |
|---|---|
| [`viewers`](docs/viewers.md) | what is written, given and voted for on Twitch and TikTok |
| [`discord`](docs/discord.md) | what one plays, shown to friends |
| [`share`](docs/share.md) | a picture or a clip, wherever one wants it |
