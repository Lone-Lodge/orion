# option

`maybe T` - a value, or nothing. A native generic sum type; the same idea as
`result` without the message. You cannot read the payload without saying what
the empty case does.

```orion
define find(k: number) -> maybe number:
    if k > 0 then some(k * 10) else none

choose find(4):
    some(v) then print_line("found {v}")
    none then print_line("not found")
```

Softer forms:

```orion
id = find(0) or 0                # what is there, or 0
if let some(v) = find(4):       # only the present case
    print_line("{v}")
```

`?` propagates: `v = find(k)?` returns none out of the enclosing function when
there is nothing, and binds `v` otherwise.

## Watch out for

There is no `unwrap`, on purpose. Orion has no panic, so an `unwrap` could only
lie and hand back a zero. Use `choose`, `if let`, `?` or `or`.
