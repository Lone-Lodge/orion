# motion

How people and animals move: legs that find the ground, recordings, and poses put right by hand.

```orion
id = create(edit who)
put(edit crowd.figures, who, id, Figure{..figure(person(1.75), vec3(0, 0, 0), vec3(0, 0, 1)), wish: vec3(0, 0, 1.4)})

# In each step:
walk(edit crowd, who, ground, 1 / 60)
```

| | |
|---|---|
| [`motion`](docs/motion.md) | walks, runs, turns, falls and gets up, on two legs or four |
| [`mimic`](docs/mimic.md) | moves as in recordings: motion matching |
| [`movebook`](docs/movebook.md) | movements from files in the folder `moves` |
| [`puppet`](docs/puppet.md) | models with bones moved by figures, and the other way |
| [`posture`](docs/posture.md) | what is put right in a move: a hand that does not reach |
