# viewers

Those who watch somebody play take part in the game. What they write, give and vote for on Twitch or
TikTok LIVE comes to the game as key presses do.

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

- **The game does not know which service it is.** `Viewer` has the name, what they `did`, their words,
  how many and what it was worth.
- **They are events in the `Screen`**, so a game that is played again, in `players`, `tester` or
  `fault`, has the same viewers do the same things in the same steps.
- **`pretend_viewers`** writes, gives and votes without any service: to build and to test with.
- **A vote** counts one for each name, the last they said, by number or by name of the choice.

| | |
|---|---|
| let them in | `viewers_of` `pretend_viewers` `let_viewers_in` `viewers_now` `close_viewers` |
| what they did | `viewers_in` `viewer_event` `somebody` `word_of` |
| a vote | `new_vote` `count_vote` `votes_for` `won_by` |

## The services, as they were in December 2026

| | what comes | what it takes |
|---|---|---|
| Twitch | chat, Bits, subscriptions, gifts of them, raids | nothing: no account, no key, no fee |
| TikTok LIVE | chat, gifts, likes, follows, shares | the program TikFinity on the computer that streams |

- **Twitch** lets anybody read an open chat under the name `justinfan` and a number. It has worked for
  many years, but Twitch does not write about it and could end it. New followers and channel points
  need that the streamer signs in, and are left out.
- **TikTok** has no open way to a LIVE. TikFinity is not made by TikTok, and what it gives for free
  is for the streamer to look up. The game only listens to it, at `ws://localhost:21213/`.

## Watch out for

- **Names and words are from strangers.** They are cut short and hold no line ends, but nobody has
  read them. Think of what a name on the screen may say, and do not save them.
- What comes faster than a game can show is cut: the oldest of a picture's viewers go first.
- `let_viewers_in` belongs outside of the step, for it listens to the net.
- Tried against stand-ins that speak as the services do, never against the real ones.

`examples/wishes` is a game where the viewers send up lanterns.
