# outside

How a game talks with other programs and services while it goes on: a line that stays open, and
requests over HTTPS. [`viewers`](../../streaming/docs/viewers.md), [`discord`](../../streaming/docs/discord.md), [`share`](../../streaming/docs/share.md),
[`tally`](../../analytics/README.md), [`fault`](../../profiling/docs/fault.md) and [`modstore`](../../mods/docs/modstore.md) stand on it. A program that uses none of them has nothing
of it inside.

```orion
edit line = line_to("tcp://irc.chat.twitch.tv:6667")

# in every picture
loop it in news_from(edit line):
    choose it:
        opened then _ = tell_line(edit line, "NICK somebody\r\n")
        told(words) then hear(words)
        lost(why) then show_words(why)
```

- **Nothing waits**, whoever is slow or not there. Ask again in the next picture.
- **A line that is lost is opened again**, after one second and then after longer and longer. `opened`
  comes each time, so say there who you are.
- **`ws://`** gives whole messages, **`tcp://`** and **`pipe:`** the bytes that have come so far.
  `pipe:` is another program on the same computer.
- **`wss://` works in a page only.** A program has no TLS of its own.
- **`claude:` works in a page that Claude shows only**: a line to Claude itself, see [`helper`](../../editor/docs/helper.md). Elsewhere it is lost at once.
- **Requests** in a program are made by `curl`, which Windows, Mac and most Linux have. Without it the
  answer has status 0 and says why. What is sent is never seen in the list of what runs.
- **An answer is at most 4 MB**, and a longer one is none. Say `most` to `ask_out` for a file.
- **A form with files in it** goes with `send_form`, and `way` in `send_out` is for a service that wants a PUT or a DELETE.

| | |
|---|---|
| a line | `line_to` `no_line` `news_from` `tell_line` `hang_up` |
| a request | `send_out` `ask_out` `send_form` `answer_from` `went_well` `finish_sending` `in_address` |
| where am I | `outside_in_page` |

## Watch out for

- **What is in a game can be read by all who have it**, a page still easier. A secret key does not
  belong there. Let the player write their own, or have a server of yours in between.
- **Whoever a game calls sees the player's address on the net**, so ask before calling somebody the
  player has not chosen.
- A page may only read an answer when the server allows it with CORS. A POST of `text/plain` arrives
  all the same.
- Android has no `curl`: lines work there, requests get status 0.

`tools/outside_test.sh` tries it all against a stand-in, as a program and in a page.
