# core

What every program has without a `use`: texts, lists, tables, numbers, `maybe` and `result`, chance and time. Only what
a program names of it is read, and what the program or another orb calls the same goes before it.

```orion
define main():
    prices = [12, 7, 31]
    dear = keep(prices, (p): p > 10)
    print_line("{length(dear)} of them, {sum(dear)} in all: {join(each(dear, (p): "{p}"), ", ")}")
```

| | |
|---|---|
| [`core`](docs/core.md) | `maybe T` and `result T` |
| [`option`](docs/option.md), [`result`](docs/result.md) | what one asks of them: `is_some`, `unwrap_or`, `is_ok`, `result_or` |
| [`text`](docs/text.md) | split, join, trim, replace, look for |
| [`regex`](docs/regex.md) | look for a pattern in a text |
| [`iter`](docs/iter.md) | `each`, `keep`, `combine`, `sort_by` and more, with a function |
| [`list`](docs/list.md), [`dict`](docs/dict.md) | everyday helpers for lists and tables |
| [`num`](docs/num.md) | `min`, `max`, `clamp`, read a number out of a text |
| [`rand`](docs/rand.md) | chance from a seed, and tokens that nobody can guess |
| [`time`](docs/time.md) | the clock and dates |
| [`assert`](docs/assert.md) | `assert(x is 42)` |
