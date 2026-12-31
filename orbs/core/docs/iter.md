# iter

Functional list operations, powered by closures. Generic over the element type:
`each` / `keep` / `combine` and friends work on a list of ANY type - `[int]`,
`[text]`, `[[int]]`, structs. A function gets its types from the list, so none are written.

```orion
doubled = each([1, 2, 3], (x): x * 2)
lengths = each(words, (s): length(s))
evens   = keep(xs, (x): x % 2 is 0)
total   = combine(xs, 0, (acc, x): acc + x)      # sum
names   = sorted(["pear", "apple"])              # numbers or texts, smallest first
ranked  = sort_by(players, (a, b): a.score > b.score)
named   = sort_by_key(players, (p): p.name)
best    = max_by(players, (p): p.score)
```

The split against `list` is exactly this: if it takes a function, it is here.
If it does not, it is there. (`sum` and `sorted` stand here beside their kin.)
