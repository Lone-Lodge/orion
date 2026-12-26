# stream

Pictures and models that are small at first and get sharp when somebody comes near, within a set amount of the graphics card's
memory. A game shows its first picture at once, and never stands still while the rest comes.

```orion
edit s = new_stream(256)                     # megabytes on the card: 256 on a computer, 64 on a phone
bark = add_picture(edit s, "colour",
    finer(embed "bark_128.jpg", 64),                      # in the program, and good enough up to 64 pixels a metre
    [finer(embed beside "bark_512.jpg", 256), finer(embed beside "bark_2048.jpg", 1024)])

# a picture
seen_at(edit s, bark, pixels_a_metre(v, away, r.height))  # by whoever draws it, for what is nearest
_ = stream(edit s)
draw_scene(edit r, v, [Copies{..trunks, more: {"bark": picture_now(s, bark)}}])   # `bark: Layers`, read with `spread_at`
```

- **`embed beside`** leaves a file out of the program and lays it in a folder beside it. In a page it is fetched, and in a
  window it is read from the disk.
- **`enough`** says how many pixels of the screen there may be to a metre of the thing before a finer version is wanted. For a picture
  that is how many of its own pixels lie on a metre.
- **What lacks the most comes first**, one version at a time and six files at once. If all that is wanted does not fit, all of it is thought of as
  farther away until it does. What is sharper than anybody sees goes back to its first version when others need the room.
- **What nobody has said `seen_at` about is not fetched.** It is asked anew for every picture.
- **Pictures** are .jpg, read a few rows at a time and packed on the card for the card it is: BC7 on a computer, ASTC on a
  phone, a quarter of the room. All smaller sizes are made on the way. The old one is shown until the new one is whole. Each version is 2, 4, 8, 16 or 32
  times as wide as the first. `what` is `"colour"`, or `"plain"` for other numbers from 0 to 1. A `"colour"` is read as light,
  so a shader does not raise it to 2.2.
- **Models, hair** and other lists come with `add_list`: the bytes are laid on the card a little at a time, and `stream` answers
  with them as a `list of u32`. A `compute` then makes corners and faces of them with `half_word` and `short_of`. The first version is unpacked by the
  program with the same function, from `words_of(embed "...")`. `kits/einar` is a short example.
- **Anything else** comes with `add_data` as its bytes, once for each version.
- **Going back:** when a list or data has to give its room to others, `stream` answers with step 0 and no bytes: `forget` what was
  made of the finer one.

| | |
|---|---|
| begin | `new_stream` `hold_at_most` `finer` `add_picture` `add_list` `add_data` |
| each picture | `pixels_a_metre` `seen_at` `stream` `picture_now` |
| unpack | `words_of` `half_word` `short_of` |
| look | `stream_bytes` `stream_left` |

Not there: videos, and a part of a picture sharper than the rest of it.
