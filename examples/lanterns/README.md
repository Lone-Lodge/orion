# An evening of lanterns

A town at dusk with over four hundred lamps: windows, lanterns in the streets, spotlights on
its towers, people who go about with a lantern in the hand, a dance round a fire, and paper
lanterns that rise over the roofs. All of them shine, and those that matter most throw
shadows. `lanterns.or` is the whole of it, on the `country`, `lamps`, `mini` and `render`
orbs. The page only adds the buttons.

```sh
orbit run examples/lanterns/lanterns.or              # in a window
orbit run examples/lanterns/lanterns.or -- count     # how long the people take
orbit web examples/lanterns/lanterns.or
python3 -m http.server -d examples/lanterns 8099     # http://localhost:8099
```

In the window G goes down to the street and up again, W, A, S and D walk, space lets paper
lanterns go, L takes the shadows away, and left and right turn the hour.
