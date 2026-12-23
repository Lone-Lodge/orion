# list

Everyday list helpers that do not need a closure. For `map` / `filter`
/ `reduce` and friends, see the `iter` orb - the split is exactly that: if it
takes a function, it belongs there.

```orion
range(4)              # [0, 1, 2, 3]
reversed([1, 2, 3])   # [3, 2, 1]
includes([1, 2], 2)   # 1
find([5, 6], 6)       # 1, the index, or -1
first([9, 8])         # 9
last([9, 8])          # 8
filled(4, 0)          # [0, 0, 0, 0]
```

Also here: `max_of`, `min_of`, `avg`, `concat`, `unique`, `take`, `drop`.

`reversed`, `take` and `drop` take a list of anything, the rest a list of
numbers.
