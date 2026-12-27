# stress

How much of one thing at a time the engine manages in sixty pictures a second: stones that lie
still, blocks that move, grass, trees, people, bodies that fall, water and lamps.

```sh
orbit run stress.or               # all of them, with the answers in the terminal
orbit run stress.or -- trees      # only that one
orbit run stress.or -- trees 400  # so many of them and no more, to look at
orbit web stress.or               # for the page, where index.html has a button and a table
```

- **It stops by itself.** It asks for twice as much each time, until pictures come late, and
  then looks for the limit in between, to within a tenth. So hardly any picture takes longer
  than two should.
- **Another program is not taken for a limit.** When something is late, only the empty ground is
  shown for a moment. If that is late too the test waits, and tries again.
- **As fine all the way.** `render` draws coarser when the card is late. Here that is held
  still from the first picture on, or the answers could not be compared. Where not even the
  empty ground keeps up it goes down first, and if that does not help, the others are held
  against the time the empty ground took.
- **The program and the card apart.** The page tells how long each of them took for the most
  that kept up. What is red is what holds it back.

Each line it writes is `kept <what> <how many> <ms between pictures>` or `late ...`, and at the
end of each thing `done <what> <how many> at most`, or `or more` when it kept up with all there is.
`busy <what>` says that the card had no time even for the empty ground.
