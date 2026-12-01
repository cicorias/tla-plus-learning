# Module 05 homework

## 1. Read generated TLA+ (20 min)

Open `Counter.tla` and find, in the translation:

1. the definition that corresponds to the label `Read`;
2. the line that makes a process's next step `Write` after `Read`;
3. the action that prevents a deadlock report when both processes finish.

Then change the algorithm so that each process increments the counter
**twice** (a loop, or the two lines repeated with new labels), re-translate,
and find the smallest possible final value of `counter` with two processes.
(Hint: assert that the counter is never that small when everyone is done,
and lower your guess until the invariant holds.)

## 2. Mutual exclusion, attempt 1 (30 min)

[`Mutex.tla`](Mutex.tla) tries to implement a lock using only a shared array
of flags. Each process waits until the other's flag is down, raises its own
flag, enters its critical section, and lowers its flag.

```sh
mise run tlc Mutex.tla
```

1. Explain the trace in two sentences.
2. Which module 05 bug is this, in disguise?

## 3. Attempt 2 (30 min)

Swap the order: raise your own flag **first**, then wait for the other
flag to be down. Edit the algorithm in a copy called `MutexRaiseFirst.tla`
(rename the module and the algorithm too), re-translate, and check.

1. Does mutual exclusion hold now?
2. What does TLC report instead? Explain the trace.

## 4. Attempt 3: Peterson's algorithm (60 min)

Add a shared variable `turn`. A process raises its flag, then sets `turn` to
the *other* process ("after you"), then waits until the other flag is down
**or** the turn has come back to itself.

Write it as `Peterson.tla` and check that:

1. mutual exclusion holds;
2. TLC reports no deadlock.

Then experiment: what breaks if a process sets `turn` to *itself* instead of
the other? What breaks if raising the flag and setting the turn are swapped?

## Self-check

Explain why "check the flag, then set the flag" and "read the counter, then
write the counter" are the same mistake.
