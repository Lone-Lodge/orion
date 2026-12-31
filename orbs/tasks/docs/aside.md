# aside

Work that another core does while the program goes on. The same code natively, where a
thread does it, and in a web page, where a worker does, with the same answer.

```orion
job = aside((s: Square): ground_of(land, s), square)      # begins at once

# On a later turn, and it never waits:
choose brought(job):
    some(ground) then put_out(ground)
    none then log("not yet")
```

| | |
|---|---|
| `aside(work, given)` | begins `work(given)` and answers with a `Job` |
| `aside_in_order(work, given)` | the same by the one helper that remembers: jobs in order, and what one leaves with `slot_set` the next finds with `slot_get` |
| `brought(job)` | what came of it, once; `none` as long as it is not done |
| `job_is_done(job)` | is it? |
| `leave_answers(on)`, `leaves_answers()` | nothing is done meanwhile, and `wait_for` leaves its answer to be taken, for who only goes through something |
| `wait_for(job)` | the answer, for who cannot go on without it |
| `can_wait()`, `wait_until_done(job)` | can one wait here, which a page cannot, and do it; then `brought` has the answer |
| `worker(first)` | a thread of its own with a value of its own, see below |
| `ask_worker(w, work, given)`, `tell_worker(w, work, given)` | has it do `work(edit its value, given)`, with an answer or without |
| `helpers()` | how many jobs there are hands for, 0 where there are none |

`loop parallel` is for what has to be done before the next line. This is for what may come a
few pictures later: `make_aside` in `roam` makes a country that way.
What belongs on the graphics card is made with the orb `gpu`, which lays it there too.

## A worker

What goes on all the time and needs much of its own, as physics does, is not to be copied there and back each time. A worker
keeps it, on a thread of its own, and only what is asked and answered goes between them:

```orion
w = worker(Town{houses: many})
job = ask_worker(w, (edit t: Town, seconds: f32) -> number: lived(edit t, seconds), 1 / 60)
```

- It does what it is asked **in that order**, so the same questions give the same answers every time.
- A `loop parallel` in a worker **has all the cores**, beside those of the program. When the program begins a loop, the helpers
  go there first: the picture waits for that one.
- Nobody else can reach what it has, so there is nothing to lock and no two that write the same.
- **Copies of a `Worker` are the same worker.** It goes, with all it had, when nobody holds it any more.
- Eight have a thread each, and more than that share them. A worker cannot ask another.
- **In a page** it is a worker of the browser, on one core, and `wait_for` cannot wait for it: ask with `brought`.

[`physics`](../../physics) is one: `physics_thread`.

## Watch out for

- **All of it is copied**, what the work holds and what it answers. Give it the part it
  needs and not the whole game. Nothing it does is seen by anybody but through its answer:
  a slot it writes is its own, and it cannot draw.
- **An answer is taken once.** `brought` gives it away, and the job is over: who asks again stops the program. So a game
  that keeps a job in what it hands on goes on from the new one, and not from a copy of the old.
- **With no helpers a job is done when somebody asks**, by `brought`, `job_is_done` or `wait_for`,
  and that takes its time. Large work is then better done here a piece at a time: ask
  `helpers()`.
- **In a page `wait_for` does the work itself** if it is not back, since a page cannot wait.
- A page makes its workers out of its own text (a `blob:`). Where that is not allowed there
  are no helpers, and the answers are the same.

## How it is made

Counts in Orion are plain numbers, so two threads may not hold the same value. A job goes
as a letter, a row of words with everything in it, and so does the answer; the helper has a
part of the heap of its own (`runtime/orion_aside.c`). Natively there are up to four helpers
and one core is left to the program; in a page at most three.

What is large is sent once. A list or a table that goes with a second job is held by the
program and gets a number, and each helper keeps it by that number; one that is changed gets a
new number, and only that part is sent. So a painted land can go with every job: 10 kB a
job on a trip over a large land, and not 700.
