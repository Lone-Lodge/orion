# pending

How much of what a picture asked for has not come yet. `gpu` tells of shaders, `soon` of what is made on another core, `stream`
and `assets` of files, `roam` and `engine` of land and things that come in pieces, and [`loading`](../loading/README.md) waits
until nobody tells anything any longer.

```orion
if not is_here(level): note_pending()       # in every picture, for as long as it is so
```

| | |
|---|---|
| `note_pending(count)` | so many things were asked for and are not there |
| `pending_now()` | what has been told since it was begun |
| `pending_from(count)` | begins anew |

What makes a picture faster and not better is nothing to wait for: `was = pending_now()` before it, and `pending_from(was)` after.
