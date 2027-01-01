# zip

Several files as one `.zip`, and what is in one. Nothing here touches a disk.

```orion
packed = zip_of([ShipFile{path: "a.txt", body: "one", runs: false}])
choose read_zip(packed, 1000):
    ok(files) then print_line(files["a.txt"])
    error(why) then print_line(why)
```

| | |
|---|---|
| zip | `zip_of` `names_in_zip` `read_zip`, which refuses one that is broken, too large or leads out of its folder; `leads_out(path)` |
| bytes made smaller | `zlib_of`, and back with `undeflated` and `undeflated_all` |
| whether a piece is whole | `crc_of`, and `crc_between` for a part of a text |
| numbers as bytes | `bytes_low_first` `bytes_high_first` `number_low_first` |

For what only your own program reads, take [`compress`](compress.md): it is smaller to have and quicker to write.
