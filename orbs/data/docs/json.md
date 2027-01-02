# json

Parse and build JSON. Written for the language server, which speaks JSON-RPC
over a pipe, but there is nothing LSP-specific in it.

## Reading

`json_read(src)` answers `ok(j)`, a `Json`, or `error(what is wrong and at which byte)`.
Nothing in a text from outside can stop the program: what is not there, or is of another
kind than you look for, answers with what you say yourself.

```
choose json_read(src):
    ok(j) then print_line("{json_whole(json_in(j, "age"), 0)}")
    error(why) then print_line(why)
```

- `json_in(j, key)` what an object holds, `json_items(j)` what a list holds, `json_names(j)` the keys
- `json_whole(j, other)`, `json_real(j, other)`, `json_truth(j, other)`, `json_words(j, other)`
- `choose j:` with `JObj`, `JArr`, `JStr`, `JNum`, `JBool` and `JNull` when the kind itself matters

A file of your own type is read with `as`, which checks every field: `(read_file(path) or "") as result Settings`.

## Performance is part of the contract

A `didChange` notification carries the WHOLE document, so a 100 KB file arrives
as one JSON string. Every scan here is single-pass and every string is cut with
one `bytes_slice`. The only byte-at-a-time path is unescaping, and it runs only
for strings that actually contain a backslash.

Building text with `result = result + one_byte` would be quadratic. If you edit
this orb, that is the mistake to not make.
