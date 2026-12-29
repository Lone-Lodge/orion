# modstore

The mods that have been fetched from a place on the net: brought one at a time, opened on another core, and kept in folders among the
saved games. It is for who writes a new place for [`mods`](../mods), as [`modio`](../modio) and [`curseforge`](../curseforge) are.

```orion
edit store = open_store("modio/1234")

# when the place has told what the player has chosen
if want_mods(edit store, wanted): tell_that_there_is_news()

# once a picture
if turn_store(edit store): tell_that_there_is_news()
```

- `want_mods` takes away those that are not among the wanted, and fetches those that are missing or have another `file` than before.
- One without a `url` is one that cannot be had now. What there is of it from before is left.
- One that is no .zip, is larger than 256 MB when it is opened, or leads out of its folder, is left out and told in the log.
- `store_folders` is what a `ModSource` gives as its `folders`, `store_page` the page of one of them. `drop_mod` takes away one, and
  `empty_store` all.

`tools/modio_test.sh` and `tools/curseforge_test.sh` try it against stand-ins.
