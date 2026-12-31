# wire

Short letters between a host and those who come to it. A program comes over UDP, and a web
page over a WebSocket at the same port. [`players`](../../multiplayer/docs/players.md) is carried by it.

```orion
edit w = open_wire(4200, "web")              # the host
edit w = wire_to("192.168.1.20:4200")        # one who comes to it

loop letter in wire_take(edit w):
    wire_send(edit w, Letter{place: letter.place, bytes: "heard"})
```

- **Nothing waits.** `wire_take` gives what has come, and `wire_send` lets go of a letter that
  would have to wait. `wire_wait` is for a host with nothing else to do.
- **Nothing is promised.** A letter may come late, twice, in another order or never. Say again
  what matters. Keep them under some 1,200 bytes, or the way there may cut them up.
- **`place`** is who a letter is from, to answer them by. The host is always place 0.
- **The page itself** is had from the host when it has a folder for it: `orbit web game.or`,
  and whoever opens `http://<this computer>:4200/` gets `index.html`. In that page `wire_to("")`
  comes back to the same host. Only files with plain names in the folder are given.
- **A page cannot be a host**, since nobody can come to it, unless the page has a way of its own to
  carry letters: `wire_by_page()`, and `carrier` in `runtime/orion_host.js`.

| | |
|---|---|
| the ends | `open_wire` `wire_to` `wire_by_page` `close_wire` `no_wire` |
| letters | `wire_take` `wire_send` `wire_wait` |

## Watch out for

- **`open_wire` lets in everybody who can reach the computer.** At home that is those on the
  same net; from outside the port has to be opened in the router, or the two
  [`meet`](../../multiplayer/docs/meet.md) with a code. Letters are not encrypted, so
  a page from an `https` address cannot come to it either.
- Addresses are four numbers and a port. Names, and the longer addresses of IPv6, are not looked up.
- At most 64 web pages at once. One that comes and says nothing is let go after five seconds,
  and one that falls silent after thirty.

`tools/wire_test.sh` lets a host, a guest and a page play in one world.
