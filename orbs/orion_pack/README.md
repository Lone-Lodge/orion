# orion_pack

How records of numbers lie in a list, and when one needs no memory of its own.

```
orion_ast_to_ir -> orion_pack -> orion_count -> orion_emit_llvm
```

A list of a type that holds only numbers, truths, plain enums and other such types
keeps the records themselves, one after the other, with nothing between them. Nobody
asks for it, and no program can tell but by its speed.

```
type Vec: x: f32, y: f32, z: f32             # 12 bytes
type Body: at: Vec, mass: number, kind: u8   # 32 bytes, as in C
```

- **Order and places** are those of a C struct: the fields as they are written, each
  at a whole multiple of its own size, the record rounded up to its largest field. So
  a list can be handed as it lies to C or to a graphics card. Where a card wants
  room between fields, write a field for it.
- **Sizes**: `f32` 4, `u8` to `u32` 1 to 4, `truth` 1, an enum without values 4,
  `number` 8. A list of `f32` or of a sized whole number lies the same way.
- **Not packed**: a record with a text, a list, a table or a function in it, one with
  a type parameter, and one over 256 bytes. A list of those holds a word per record.

The pass takes the finished IR and turns

- `xs[i].at.x` into a read of those four bytes,
- `xs[i] = Body{..xs[i], at: p}` into writes of the fields, with no record made,
- a record that is made and only read from into its fields,
- an `edit` variable of a record that is only set and read into a variable per number.

A variable that is handed on whole stays whole, and so does one that takes a parameter.
A record that is kept, returned or handed to a function is made as before: reading
one whole from a list copies it.

A packed list says itself how it lies (`runtime/orion_heap.c`, "Lists"), so code that
does not know its type can read it too. `emit_shapes` writes the table it looks in.
