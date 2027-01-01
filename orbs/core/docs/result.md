# result

`result T` - a value, or an error message. A native generic sum type. The
point is that you cannot look at the value without saying what happens in the
error case: `choose` is exhaustive, so the compiler makes you follow up.

```orion
define safe_div(a: number, b: number) -> result number:
    if b is 0 then error("divide by zero") else ok(a / b)

choose safe_div(10, 0):
    ok(v) then print_line("got {v}")
    error(m) then print_line("error: {m}")
```

Softer forms when you do not want to branch by hand:

```orion
n = safe_div(10, 0) or 0 - 1            # what it gave, or -1
if let ok(v) = safe_div(10, 2):         # only the happy path
    print_line("{v}")
```

`?` propagates: `v = safe_div(a, b)?` returns the Err out of the enclosing
function and binds `v` to the Ok payload otherwise.

## Watch out for

There is deliberately no `unwrap`. Orion has no panic, so it could only lie and
hand back a zero. Use `choose`, `if let`, `?` or `or`.
