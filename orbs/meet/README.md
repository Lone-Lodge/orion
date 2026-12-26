# meet

Players find each other over the internet with a code, and then play straight between them.
There is no server, no account and nothing to pay. [`players`](../players) is played over it.

```orion
edit m = invite(4200)                    # the host: m.code is for the friend
edit m = come_by("K7QM-4TXR-9DPA")       # the friend

# each turn of the program's loop
keep_meeting(edit m)
carry(edit m.wire, edit game)
```

Who may help is said in one line, and unless the game says so nobody outside is asked:

| `help:` | the code | who sees what |
|---|---|---|
| `no_help()` | long, holds the addresses | nobody. Works on the same home net, or where the host's port is open in the router |
| `address_help()` | long, and the friend sends one back | Cloudflare sees each player's address, and tells them it |
| `code_help()` | twelve letters | Cloudflare as above. Three open notice boards (Mosquitto, HiveMQ, EMQX) see the players' addresses, and a locked note |

With `Help{finders: .., boards: ..}` a game names its own: any STUN server, any MQTT broker.

- **A long code goes both ways.** The host gives `m.code`. When the friend's `m.reply` is not
  empty the host needs it: `hear_reply(edit m, reply)`. A program that can be reached needs no
  reply, and its code is good for all who come. A page makes a new code for each friend.
- **A short code goes one way**, and is good for as many as the game takes.
- **`linked`** says that there is a way, and **`why`** what is in the way: that nobody answers
  to the code, that no board does, or that no way goes through.
- **A way that is lost is found again** by itself with a short code. A page with a long one
  needs a new.
- **Nothing waits.** Names are looked up while the game goes on.
- `plain_meeting(wire)` is a wire as it is, for a game that has both kinds.

## What it cannot do

- **Get through everywhere.** Both write to each other at once, so that both routers let the
  answer in. A net that gives each receiver another port, as some firms, schools and mobile
  nets do, has no such way. Only a server between them would help, and that costs.
- **Let a page and a program meet.** Pages speak WebRTC and programs plain UDP. On the same net
  a page can come to a program as `wire` has it.
- **Work in a page that may not use WebRTC**, as one shown on claude.ai.
- **Promise the boards.** They are open to all, meant most of all for trying things out, and may
  be gone tomorrow. The three are asked at once, and one is enough. A game that many play
  should name a board of its own.
- **Hide an address from the friend.** To play straight with somebody is to know their address.
- **Lock the game's letters between programs.** Between pages the browser does. The code and the
  notes on the boards are locked either way.

`tools/meet_test.sh` plays it: programs, pages, and two homes with a router each. It asks nobody
outside; `tests/meet/helpers.js` stands in for them.
