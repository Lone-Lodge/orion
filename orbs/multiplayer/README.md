# multiplayer

Several players in one world, and how they find each other.

```orion
edit m = invite(4200)                                # the host: m.code is for the friend
edit m = come_by("K7QM-4TXR-9DPA")                   # the friend

# In each turn:
keep_meeting(edit m)
carry(edit m.wire, edit game)
```

| | |
|---|---|
| [`players`](docs/players.md) | everybody takes the same steps |
| [`meet`](docs/meet.md) | a code to a friend, with no server between |
