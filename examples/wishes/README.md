# Lanterns from the viewers

A jetty by a fjord at dusk. Whoever writes in the chat of a stream sends up a lantern with their name,
a gift is a large one of gold, and every half minute they have voted for the weather. The viewers
are pretended until you choose a channel. It tries `viewers`, `share`, `discord`, `tally` and `fault`.

```sh
orbit run examples/wishes/wishes.or
orbit web examples/wishes/wishes.or
python3 -m http.server -d examples/wishes 8099     # http://localhost:8099

orbit run examples/wishes/receiver.or              # takes tallies and faults, on this computer
orbit run examples/wishes/wishes.or -- 8098        # sends them there, after a yes; ?port=8098 in the page
ORION_FAULT=fault-1.save orbit run examples/wishes/wishes.or
```

`step` in `wishes.or` is the game, and it does not know where viewers come from. "Make a mistake" stops it on
purpose, to show what is left when it is started again.
