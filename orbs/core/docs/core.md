# core

The two types every program is allowed to assume: `maybe T` is a value or
nothing, `result T` is a value or a message.

```orion
define find(k: number) -> maybe number:
    if k > 0 then some(k * 10) else none

choose div(84, 2):
    ok(v)    then v
    error(m) then print_line(m)
```

`some` / `none` / `ok` / `error` are the spoken names; `Some` / `None` / `Ok` /
`Err` are what the variants are declared as, and both read. The spoken ones
resolve LAST, so a function of your own by that name keeps its meaning -
`file.ok(handle)` still asks whether a handle is open.

What one asks of them is in [`option`](option.md) and [`result`](result.md).
