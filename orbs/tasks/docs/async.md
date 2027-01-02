# async

Tasks: real suspension, one stack each.

Every task gets its own stack - Windows fibers, ucontext elsewhere - so
`yield_now()` suspends and the scheduler resumes exactly where it stopped.
Cooperative and single-threaded on purpose: `loop parallel:` is the parallel
primitive, this is the concurrency one.

```orion
t1 = spawn(worker, 10)        # a function, and what it takes
t2 = spawn(worker, 20)
a = await(t1)                 # its answer, when it is done; the others run meanwhile
b = await(t2)
both = spawn(load, "map.txt", 2)          # as many arguments as it takes, of any type
late = spawn((): "{a} and {b}")           # or none

define worker(n: number) -> number:
    edit total = 0
    loop i in 0 until n:
        total += i
        yield_now()           # another task gets a turn here
    total
```

## Watch out for

`spawn(load, "map.txt", 2)` is a `Promise<T>`, where `T` is what `load` answers, and `await` answers a `T`.
A list of them is a `list of Promise<number>`.

A task is awaited ONCE: keep the answer in a name. Awaiting it again stops the program, and so does a
1025th task while 1024 are under way. `task_count()` says how many there are.

Where the platform has no stack switching, `spawn` runs the closure right away
and `yield_now()` does nothing. A non-yielding task still gives the same
answer, so a program written against this orb is portable even where the
suspension is not.

## Status

No consumer in the workspace. It works and it is tested, but nothing has needed
it yet - so it is unproven against a real caller's shape.
