# Module 08 — Two-phase commit and refinement

> **Part II** · about 4 hours · prerequisite: [module 07](../07-messages-and-failures/README.md)

## Overview

A bank transfer debits an account in one database and credits an account in
another. Either both happen or neither does. Getting several machines to
make one all-or-nothing decision is the **atomic commit** problem, and
**two-phase commit** (2PC) is the classic solution.

This module uses it to teach the most powerful idea in TLA+: writing
*what* a system must do and *how* it does it as two separate specs, and
having TLC check that the second implements the first. The specs follow
Leslie Lamport's well-known formulation.

## You will learn

- How to write a specification of a *problem* with no protocol in it
- The two-phase commit protocol, as a spec
- **Refinement**: what it means for one spec to implement another, and how
  to check it with `INSTANCE`
- 2PC's famous weakness — it **blocks** when the coordinator fails — as a
  liveness failure TLC can show you

## What: transaction commit

[`TCommit.tla`](TCommit.tla) describes the goal. There is a set `RM` of
**resource managers** (the participating databases). Each is in one of four
states:

```
            Prepare             Decide (commit)
  working ----------> prepared ----------------> committed
     |                    |
     |      Decide (abort)|
     +--------------------+--------------------> aborted
```

```tla
VARIABLE rmState

canCommit    == \A r \in RM : rmState[r] \in {"prepared", "committed"}
notCommitted == \A r \in RM : rmState[r] /= "committed"

Prepare(r) ==
    /\ rmState[r] = "working"
    /\ rmState' = [rmState EXCEPT ![r] = "prepared"]

Decide(r) ==
    \/ /\ rmState[r] = "prepared"
       /\ canCommit
       /\ rmState' = [rmState EXCEPT ![r] = "committed"]
    \/ /\ rmState[r] \in {"working", "prepared"}
       /\ notCommitted
       /\ rmState' = [rmState EXCEPT ![r] = "aborted"]
```

Look at what `Decide(r)` does: an RM commits only if *every* RM is prepared
or committed. It reads everybody's state in one step. No real database can
do that — and that is fine. This is not a protocol. It is the
**requirement**, written as the simplest state machine that obviously
satisfies it. There are no messages and no coordinator.

Its key property:

```tla
TCConsistent ==
    \A r1, r2 \in RM : ~(rmState[r1] = "aborted" /\ rmState[r2] = "committed")
```

```sh
cd modules/08-two-phase-commit
mise run tlc TCommit.tla
```

## How: two-phase commit

[`TwoPhase.tla`](TwoPhase.tla) is a protocol real machines could run. It
adds a coordinator — the **transaction manager** (TM) — and messages.

```
        RM                      TM                      RM
        |--- Prepared --------->|                        |
        |                       |<-------- Prepared -----|      phase 1: vote
        |                       |
        |                   (all in?)
        |<------ Commit --------|-------- Commit ------->|      phase 2: decide
```

1. An RM that is ready sends `Prepared` to the TM. From then on it has
   promised to commit if told to, and may no longer abort by itself.
2. When the TM has `Prepared` from **all** RMs it may send `Commit`. At any
   time before that it may give up and send `Abort`.
3. RMs obey.

State: `rmState` as before, plus `tmState`, `tmPrepared` (who the TM has
heard from) and `msgs` — the "set, never removed" network of module 07.

```tla
TMCommit ==
    /\ tmState = "init"
    /\ tmPrepared = RM                          \* everyone has voted yes
    /\ tmState' = "done"
    /\ msgs' = msgs \cup {[type |-> "Commit"]}
    /\ UNCHANGED <<rmState, tmPrepared>>

RMRcvCommitMsg(r) ==
    /\ [type |-> "Commit"] \in msgs
    /\ rmState' = [rmState EXCEPT ![r] = "committed"]
    /\ UNCHANGED <<tmState, tmPrepared, msgs>>
```

Every action touches the state of one participant and the network. Nobody
peeks at anybody else.

## Refinement: the "how" implements the "what"

Near the bottom of `TwoPhase.tla`:

```tla
TC == INSTANCE TCommit

Consistent        == TC!TCConsistent
ImplementsTCommit == TC!TCSpec
```

`INSTANCE TCommit` imports the other module. `TCommit` has a constant `RM`
and a variable `rmState`; `TwoPhase` has things with the same names, so they
are matched up automatically. `TC!TCSpec` is then `TCommit`'s specification,
read in terms of `TwoPhase`'s `rmState`.

Checking `ImplementsTCommit` as a property asks TLC:

> Take any behaviour of two-phase commit. Hide everything except `rmState`.
> Is what remains a behaviour that `TCommit` allows?

That is **refinement** (or *implementation*). Step by step it means: every
step of `TwoPhase` either changes `rmState` in a way that `TCNext` permits,
or does not change `rmState` at all. The second case is common — `TMCommit`
sends a message and changes no `rmState` — and it is fine, because
`TCSpec` allows stuttering steps. *This is why stuttering was built into
every spec since module 03.*

```sh
mise run tlc TwoPhase.tla
```

It passes: `Consistent`, `ImplementsTCommit`, and a liveness property we
will come to.

Why go to the trouble, when checking the invariant `Consistent` directly
also works? Because the high-level spec says *everything* that matters about
the outcome, not one property you happened to think of. If `TwoPhase` let an
RM go from `committed` back to `working`, `Consistent` would not notice.
`ImplementsTCommit` would.

### When the names do not match

If the implementation represents things differently, you say how to
translate with `WITH`:

```tla
TC == INSTANCE TCommit WITH rmState <- [r \in RM |-> Translate(lowLevelState[r])]
```

The expression on the right is a **refinement mapping**: a recipe for
computing the abstract state from the concrete one. Module 09 uses one to
show that Paxos implements consensus.

## A bug, seen two ways

[`TwoPhaseBuggy.tla`](TwoPhaseBuggy.tla) differs from `TwoPhase.tla` in one
line (homework: find it from the trace). Check it both ways:

```sh
mise run tlc TwoPhaseBuggy.cfg            # invariant Consistent is violated
mise run tlc TwoPhaseBuggy.refine.cfg     # the refinement check fails - one step EARLIER
```

The invariant fails at the state where one RM has committed and another has
aborted. The refinement check fails at the *step* where an RM commits while
another is still `working` — a step `TCommit` does not allow — before any
inconsistent state exists. Refinement catches the illegal move; the
invariant only catches its consequences.

## 2PC blocks

Now liveness. `TwoPhase.tla` defines:

```tla
TPFairSpec == TPSpec /\ WF_vars(TPNext)

AllDecided == \A r \in RM : rmState[r] \in {"committed", "aborted"}
EventuallyAllDecided == <>AllDecided
```

and it holds — as long as nothing fails. [`TwoPhaseCrash.tla`](TwoPhaseCrash.tla)
adds one action, using `EXTENDS TwoPhase` to reuse everything else:

```tla
TMCrash ==
    /\ tmState = "init"
    /\ tmState' = "crashed"
    /\ UNCHANGED <<rmState, tmPrepared, msgs>>
```

```sh
mise run tlc TwoPhaseCrash.cfg         # deadlock
mise run tlc TwoPhaseCrash.live.cfg    # liveness violation; Consistent still holds
```

An RM prepares; the TM crashes; that RM is stuck. It promised not to abort
by itself, and nobody is left to tell it to commit. It must wait — holding
its locks — until the TM is repaired. Safety is intact; liveness is gone.

This is not a bug in the spec. It is a true and well-known property of
two-phase commit: it is a **blocking** protocol. Removing the single point
of failure requires the participants to *agree* on the outcome without a
fixed coordinator, which is the consensus problem — module 09.

## Checkpoints

<details><summary>TCommit's Decide action reads every RM's state at once. Why is that acceptable?</summary>

`TCommit` is a specification of the problem, not a protocol. It defines the
allowed outcomes in the simplest way possible. Implementability is the job
of `TwoPhase`; the refinement check connects the two.

</details>

<details><summary>TMRcvPrepared changes tmPrepared but not rmState. What does TCommit "see" during that step?</summary>

Nothing: a stuttering step. Refinement requires each low-level step to map
to a high-level step *or* to a stuttering step.

</details>

<details><summary>Why may an RM abort unilaterally while "working" but not once "prepared"?</summary>

Once it has sent `Prepared`, the TM may already have counted its vote and
sent `Commit` to others. Aborting now could produce "one committed, one
aborted". Sending `Prepared` is a promise; the uncertainty that follows is
exactly what makes 2PC block.

</details>

## Key takeaways

- Specify the problem first, as the simplest state machine that has only
  acceptable behaviours. It may be completely unimplementable.
- A protocol **refines** it if every protocol step is an allowed high-level
  step or a stuttering step. Check with `INSTANCE` and a `PROPERTY`.
- Refinement is stronger than any single invariant, and fails earlier.
- 2PC is safe but blocks if the coordinator dies after participants prepare.

**Next:** [homework](homework.md), [quiz](quiz.md), then
[module 09](../09-consensus/README.md).
