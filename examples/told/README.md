# A place in words

A short text of named things becomes a country to look at and walk in, thing by thing while
it is written. What the text wishes is tried on what was built: press a wish to walk the way
or see the view. `told.or` is the whole of it, on the `sketch` and `country` orbs.

```sh
orbit run examples/told/told.or                       # a valley, in a window
orbit run examples/told/told.or -- my.sketch          # your own: save the file, and it is there
orbit run examples/told/told.or -- my.sketch check    # what is wrong, and which wishes hold
orbit run examples/told/told.or -- guide              # how a sketch is written
orbit web examples/told/told.or
python3 -m http.server -d examples/told 8099          # http://localhost:8099
```

`check` ends with 0 only if every wish holds, so an AI in a terminal can write a place, check
it and mend it by itself.

In the page one says what one wants to see in one's own words, and Claude writes the text. It
is told what did not hold, and mends it, at most twice. That works where the page may ask
Claude, as when it is an artifact on claude.ai. Anywhere else there are three ready places,
the text can be changed by hand, and names can be dragged.

In the window the mouse turns and the right button moves, 1 to 9 show a wish, space goes up
again, and left and right turn the hour.
