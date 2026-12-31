# tasks

Work that goes on beside the program, and what is waited for.

```orion
job = aside((s: Square): ground_of(land, s), square)      # begins at once, on another core

# On a later turn, and it never waits:
choose brought(job):
    some(ground) then put_out(ground)
    none then note_pending()
```

| | |
|---|---|
| [`aside`](docs/aside.md) | work on another core, in a program and in a page |
| [`async`](docs/async.md) | tasks that take turns on one core |
| [`pending`](docs/pending.md) | how much is asked for and not here yet |
