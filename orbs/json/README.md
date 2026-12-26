# json

Parse and build JSON. Written for the language server, which speaks JSON-RPC
over a pipe, but there is nothing LSP-specific in it.

Values map onto Orion's own dynamic shapes: an object is a `table`, an array is
a list, a string is `text`, a number and a bool are ints, null is 0. That is
exactly how the compiler's own AST is carried around, so nothing new is needed
to hold a parsed document.

## Text that may not be JSON

`json_read(src)` answers `ok(object)`, or `error(what is wrong and at which
byte)`. Use it for everything that comes from outside. `json_parse(src)` is for
text you know is right: it stops the program when it is not. Both want an object
at the top.

A key that is not there reads as nothing: 0, `""`, an empty object or list. A key
that holds something else than the reader's kind stops the program; ask
`json_kind(o, key)` first. What is INSIDE a list is not checked.

## Numbers with decimals

A table holds whole numbers, so `json_read` drops the `.5` of `1.5`. `json_tree(src)`
answers with a `Json` that keeps it, and that `json_stringify` writes back:
`json_real(json_in(tree, "mass"), 1)`. `json_in`, `json_items`, `json_real` and
`json_words` answer with nothing, or with what you say, where something else stands.
`json_names` tells which names an object has.

## Performance is part of the contract

A `didChange` notification carries the WHOLE document, so a 100 KB file arrives
as one JSON string. Every scan here is single-pass and every string is cut with
one `bytes_slice`. The only byte-at-a-time path is unescaping, and it runs only
for strings that actually contain a backslash.

Building text with `result = result + one_byte` would be quadratic. If you edit
this orb, that is the mistake to not make.
