# Module 05 — Concurrency and PlusCal

> **Part I** · about 4 hours · prerequisite: [module 04](../04-data-structures/README.md)

## Overview

This is the module where model checking starts to earn its keep. Two
processes that are each obviously correct produce a wrong answer together,
and TLC finds the schedule that does it. You will model concurrency directly
in TLA+, then meet **PlusCal**, a pseudocode-like language that writes the
TLA+ for you.

## You will learn

- How concurrency is modelled: **interleaving** and program counters
- What a **race condition** looks like in a trace
- What **atomicity** means, and why choosing it is the central modelling
  decision
- PlusCal: processes, labels, `await`, and how to translate and check it
- Mutual exclusion

## Two processes, one counter

Two processes each run this:

```
tmp := counter
counter := tmp + 1
```

Starting from 0, the counter should end at 2. Open
[`LostUpdate.tla`](LostUpdate.tla) to see how to say that in TLA+.

Each process needs to remember where it is, so there is a **program
counter** per process, alongside its local variable:

```tla
VARIABLES counter, tmp, pc

Init ==
    /\ counter = 0
    /\ tmp = [p \in Procs |-> 0]
    /\ pc = [p \in Procs |-> "read"]
```

Each line of the program becomes an action, guarded by the program counter:

```tla
Read(p) ==
    /\ pc[p] = "read"
    /\ tmp' = [tmp EXCEPT ![p] = counter]
    /\ pc' = [pc EXCEPT ![p] = "write"]
    /\ UNCHANGED counter

Write(p) ==
    /\ pc[p] = "write"
    /\ counter' = tmp[p] + 1
    /\ pc' = [pc EXCEPT ![p] = "done"]
    /\ UNCHANGED tmp
```

And the heart of it:

```tla
Next ==
    \/ \E p \in Procs : Read(p) \/ Write(p)
    \/ Finished
```

*Some* process takes *one* step. This is the **interleaving** model of
concurrency: a concurrent execution is a single sequence of steps, each
belonging to one process, in any order. TLC explores every order.

```sh
cd modules/05-concurrency-and-pluscal
mise run tlc LostUpdate.tla
```

```
Error: Invariant NoLostUpdate is violated.
State 1: counter = 0   pc = [p1 |-> "read",  p2 |-> "read"]    tmp = [p1 |-> 0, p2 |-> 0]
State 2: counter = 0   pc = [p1 |-> "read",  p2 |-> "write"]   p2 reads 0
State 3: counter = 0   pc = [p1 |-> "write", p2 |-> "write"]   p1 reads 0
State 4: counter = 1   pc = [p1 |-> "done",  p2 |-> "write"]   p1 writes 1
State 5: counter = 1   pc = [p1 |-> "done",  p2 |-> "done"]    p2 writes 1
```

Both read 0; both write 1; one increment is lost. This is a **race
condition**: the result depends on the order of steps. It is the cash
machine bug from module 00, and you will meet it again as two servers, and
again as two LLM agents editing one file.

## Atomicity is a modelling decision

An action is **atomic**: it happens completely, with nothing in between. The
bug exists because we modelled read and write as *two* actions. Had we
written one action `counter' = counter + 1`, there would be no bug in the
spec — and the spec would be lying if the real system reads and writes
separately.

> Every time you write an action you are claiming: *in the real system,
> nothing else can happen in the middle of this.* Make the action too big
> and you hide bugs. Make it too small and you drown in states.

A workable rule: a step may contain at most one access to shared state
(one read *or* one write of something another process can touch). Local
computation is free.

## PlusCal

Writing program counters by hand gets tedious. **PlusCal** is an algorithm
language that lives inside a comment in a `.tla` file and is translated into
exactly the kind of TLA+ you just read. [`Counter.tla`](Counter.tla):

```
(* --algorithm Counter
variables counter = 0;

process proc \in Procs
variables tmp = 0;
begin
  Read:
    tmp := counter;
  Write:
    counter := tmp + 1;
end process;

end algorithm; *)
\* BEGIN TRANSLATION
   ... generated TLA+ ...
\* END TRANSLATION
```

- `variables` declares global variables with initial values.
- `process proc \in Procs` declares one process per element of `Procs`.
  Inside a process, `self` is the process's own identity.
- `:=` is assignment. (This is PlusCal, so assignment exists; in the
  generated TLA+ it becomes `tmp' = ...`.)
- **Labels** (`Read:`, `Write:`) are the important part. *Everything from
  one label to the next is one atomic step.* Labels are how you state
  atomicity in PlusCal.

Translate and check:

```sh
mise run pcal Counter.tla       # rewrites the block between BEGIN/END TRANSLATION
mise run tlc Counter.tla
```

Scroll through the generated TLA+. You will recognise it: a `pc` variable,
one action per label, `Next` as "some process takes a step", plus a
`Terminating` action so that finishing is not reported as deadlock. The
translator invents the label `"Done"` for a finished process, which is why
the invariant below the translation reads `pc[p] = "Done"`.

Two rules that save confusion:

- **Never edit the generated block.** Edit the algorithm and re-translate.
- **Re-translate after every edit**, or TLC will check the old algorithm.

### PlusCal in one table

| PlusCal | Meaning |
|---|---|
| `x := e;` | assignment |
| `await cond;` | this step can only happen when `cond` is true (a guard) |
| `if c then ... else ... end if;` | branch |
| `while c do ... end while;` | loop (the `while` must have a label) |
| `either ... or ... end either;` | nondeterministic choice between blocks |
| `with x \in S do ... end with;` | nondeterministic choice of a value |
| `skip;` | do nothing |
| `goto L;` | jump to label L |
| `fair process ...` | a process that is not starved (module 06) |

`either` and `with` are how PlusCal expresses "any of these may happen" —
the `\/` and `\E` of TLA+.

## Fixing the counter

[`CounterLock.tla`](CounterLock.tla) protects the counter with a lock:

```
  Acquire:
    await ~locked;
    locked := TRUE;
  Read:
    tmp := counter;
  Write:
    counter := tmp + 1;
  Release:
    locked := FALSE;
```

`await ~locked; locked := TRUE;` under a single label is one atomic step:
"wait until the lock is free and take it". That is the definition of a lock.
If you split it into two labels you rebuild the original race, one level up
— which is this module's homework.

```sh
mise run tlc CounterLock.tla
```

It also checks **mutual exclusion**: no two processes are between `Acquire`
and `Release` at the same time.

```tla
InCritical(p) == pc[p] \in {"Read", "Write", "Release"}
MutualExclusion == \A p, q \in Procs : p /= q => ~(InCritical(p) /\ InCritical(q))
```

## PlusCal or plain TLA+?

| | PlusCal | TLA+ |
|---|---|---|
| Reads like | pseudocode | maths |
| Best for | algorithms with sequential control flow per process | protocols described as events ("when a message arrives...") |
| Atomicity | labels | each action |
| Properties and invariants | written in TLA+ either way | TLA+ |

Most of this course from here on uses plain TLA+, because distributed
protocols and agent harnesses are naturally "a set of things that can
happen". You need to read both.

## Checkpoints

<details><summary>With three processes in LostUpdate, what final values of counter are possible?</summary>

1, 2 or 3. All three can read 0 before anyone writes (final value 1), and
every partial overlap in between is possible too. Change `Procs` in the
config and add an invariant such as `AllDone => counter /= 1` to see TLC
produce each one.

</details>

<details><summary>In Counter.tla, what happens if you delete the label <code>Write:</code>?</summary>

Read and write become one atomic step, and `NoLostUpdate` passes. The
algorithm did not get better; the *model* got coarser. Whether that is
honest depends on whether the real system can be interrupted between the
two.

</details>

<details><summary>Why is the PlusCal algorithm inside a comment?</summary>

So that the file is still a valid TLA+ module. The TLA+ tools ignore the
comment and read the generated translation; the PlusCal translator reads the
comment and writes the translation.

</details>

## Key takeaways

- Concurrency = interleaving: `Next` lets any one process take one step.
- A race condition is a wrong result that depends on the order of steps;
  TLC finds the order.
- Atomicity is the modeller's claim about what cannot be interrupted. In
  PlusCal, labels state it.
- PlusCal is translated to TLA+; properties are always written in TLA+.

**Next:** [homework](homework.md), [quiz](quiz.md), then
[module 06](../06-liveness-and-fairness/README.md).
