# known

A text without what the one who gets it has already, as when both have the same game and only what happened in it is to be sent.

```orion
both = known_pieces(new_game)
sent = without_known(my_game, both)
choose with_known(sent, both):
    ok(whole) then open(whole)
    error(why) then print_line(why)
```

Pieces are cut where the bytes themselves say, so what has moved is still found. Who has another `new_game` is told, unless all that was left out is in it.
