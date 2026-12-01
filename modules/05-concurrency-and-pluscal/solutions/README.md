# Module 05 — solutions

## 1. Reading the translation

1. `Read(self) == /\ pc[self] = "Read" /\ tmp' = [tmp EXCEPT ![self] = counter] ...`
2. `/\ pc' = [pc EXCEPT ![self] = "Write"]` inside `Read(self)`.
3. `Terminating`, which is enabled when every process is at `"Done"` and
   leaves all variables unchanged.

With two processes each incrementing twice, the smallest final value is
**2**, out of a possible 4. `AllDone => counter >= 2` holds as an invariant
and `AllDone => counter >= 3` does not; the trace TLC prints for the second
is a schedule that loses two of the four increments. Read it step by step:
it is less obvious than "both read 0".

## 2. Attempt 1

Both processes check the other's flag while both flags are down; both then
raise their flag and both enter the critical section.

It is the lost update again. "Check the other flag" is a read of shared
state, "raise my flag" is a write, and they are separate steps, so another
process can act in between. This shape has a name — **check-then-act**, or
*time of check to time of use* — and it comes back in module 12 as an
approval that is checked at one moment and used at another.

## 3. Attempt 2

[`MutexRaiseFirst.tla`](MutexRaiseFirst.tla).

1. Yes — mutual exclusion holds.
2. TLC reports **deadlock**: both processes raise their flags, and each then
   waits for the other's flag to come down, for ever.

Safe but stuck. Being stuck never violates an invariant, which is why
"nothing bad happens" is not a complete specification. Module 06 gives you
the vocabulary for the other half.

## 4. Peterson

[`Peterson.tla`](Peterson.tla):

```
      Raise: flag[self] := TRUE;
      Yield: turn := 1 - self;
      Wait:  await ~flag[1 - self] \/ turn = self;
      CS:    skip;
      Lower: flag[self] := FALSE;
```

Why it works: if both processes are waiting, both flags are up, so each is
waiting for `turn = self`. `turn` has a single value, so exactly one of them
proceeds — no deadlock. And a process enters only when the other is not
interested or has yielded *after* it did — mutual exclusion.

The solution's config also checks `NoStarvation`, a liveness property, and
the process is declared `fair process`. Both are explained in module 06;
come back and re-read this file then.

Experiments:

- **`turn := self`**: mutual exclusion fails. Both processes can claim the
  turn and each sees `turn = self` at the moment it checks.
- **Yield before Raise**: mutual exclusion fails. Process 0 sets turn := 1;
  process 1 sets turn := 0, raises its flag, and enters (flag[0] is still
  down); process 0 then raises its flag and enters too (turn = 0).

Both variants look plausible on paper. This is the argument for model
checking in miniature.
