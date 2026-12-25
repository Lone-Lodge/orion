# A wet street in the evening

Lit windows, signs, street lamps, parked cars and a tram, mirrored in the puddles and in the
shop windows. Mirrors take what is in the picture from the picture before, and all else from
the blocks that light bounces on, so a sign behind the one who looks shines in the water too.

64 blocks of houses are 58 000 things. Down in the street most of them are behind the
nearest walls, and `render` finds that out on the graphics card and leaves them out: from
where one begins about 3 000 are drawn, and without it 16 000.

```sh
orbit run examples/street/street.or                # in a window
orbit web examples/street/street.or
python3 -m http.server -d examples/street 8099     # http://localhost:8099
```

In the window the mouse turns, the wheel, W and S go, left and right turn the hour, up and
down let the water rise and sink, F is mist and B is light that bounces, on and off.
