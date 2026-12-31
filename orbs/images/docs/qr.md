# qr

An address as a square that a phone's camera reads.

```orion
print_line(qr_lines(qr_of("https://192.168.1.20:4430/")))   # in a terminal

code = qr_of(address)
is_dark = code[y * qr_across + x]                             # to draw it yourself
```

One size: 29 squares across (version 3, the least mending), for at most 53 bytes. That is enough for an
address on the own network, and a longer text is refused with a fault rather than cut. Leave four
squares of light around it, and draw it dark on light.
