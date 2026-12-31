# nearby

Who is near a place, among thousands. The systems of a game have it as `foes: all(at, life)` and `near(foes, at, 12)`, and need
not `use` it.

```orion
type Row: name: text, at: Vec3

known = new_rows(rows, loop r in rows: collect r.at)
loop r in rows_near(known, vec3(0, 0, 0), 12): greet(r)
```

| | |
|---|---|
| `new_rows(rows, spots)` | the rows, and where each of them is |
| `rows_in(known)` | all of them, in the order they were given |
| `rows_near(known, at, far)` | those that are no farther away than `far` metres, in that order too |

The land is divided in squares, so it costs what is near and not what there is.
