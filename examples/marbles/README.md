# marbles

Marbles on a round table in the air. Push the blocks about, and each other over the edge.

```sh
cd examples/marbles
orbit web marbles.or                          # the page, for those who come with a browser
orbit run marbles.or                          # a window, and others can join
orbit run marbles.or -- join 192.168.1.20     # from another computer
orbit run marbles.or -- invite                # says a code for a friend, who writes
orbit run marbles.or -- meet <code>
orbit run marbles.or -- serve                 # only hosts
orbit run marbles.or -- count                 # four that play by themselves, and what it costs
```

While it runs, whoever is on the same net can open `http://<this computer>:4200/` and is in
the game, on a phone too.

Opened from anywhere else, the page shows two screens: two programs, each with a world of its
own, and a net between them that can be made slow, made to lose things, and cut. Left is W, A, S,
D and space, right is the arrows and Enter.

Opened as a page of its own it also has "Play with a friend": send a code in a chat, paste the
answer, and the two pages play straight with each other. As it stands nobody outside is asked
for help, so both have to be on the same net. `who_helps` in `marbles.or` is the line that
says so, and `address_help()` there lets them be anywhere.

Windows and routers may ask before they let others in at the port.
