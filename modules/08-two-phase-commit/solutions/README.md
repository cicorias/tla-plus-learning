# Module 08 — solutions

## 1. The bug

1. r1 prepares. The TM receives r1's `Prepared`. The TM sends `Commit`
   although r2 and r3 have not voted. r1 receives `Commit` and commits. r2,
   still `working`, chooses to abort. One committed, one aborted.
2. `TMCommit`. Its guard reads `tmPrepared /= {}` ("somebody has voted yes")
   where it must read `tmPrepared = RM` ("everybody has").
3. The refinement trace stops at state 5 — r1 commits while r2 and r3 are
   `working` — one step before the invariant fails. `TCommit` does not allow
   committing unless all are prepared, so the step itself is illegal. In a
   large spec, a failure reported at the illegal *step* is far easier to
   diagnose than a broken invariant many steps downstream.

## 2. Mutations

1. **Nothing fails.** The protocol can no longer abort early on an RM's
   initiative, but every remaining behaviour is still allowed by `TCommit`
   and still terminates. Removing behaviours never breaks safety or
   refinement. To notice the lost capability you need a *witness*: an
   invariant such as "no RM is ever aborted while the TM is still in init",
   expected to be violated.
2. `Consistent` and `ImplementsTCommit` fail: the TM may already have sent
   `Commit`.
3. `Consistent` and `ImplementsTCommit` fail: the TM can send `Abort` after
   `Commit`, and both messages sit in `msgs` for different RMs to act on.
   `EventuallyAllDecided` fails as well — RMs can flip between committed and
   aborted for ever while another RM is never scheduled.
4. `EventuallyAllDecided` fails (and TLC reports a deadlock first unless
   deadlock checking is off): if one RM aborts unilaterally the TM can
   never commit and now cannot abort, so prepared RMs wait for ever.
   Safety is unaffected.
5. All three properties still hold: an RM that is not prepared can never
   see a `Commit` in the correct protocol, so the guard is redundant. But
   TLC now reports a **deadlock**. In the original, "receive Commit again"
   was a step that changed nothing, and that self-loop is what kept the
   finished protocol from looking stuck. With the guard, the final state
   has no successor at all. This is termination, not a bug — say so with
   `CHECK_DEADLOCK FALSE` or an explicit "done" action (module 03).

## 3. State counts

With `TwoPhase.cfg` as shipped (which includes liveness checking):

| RMs | distinct states |
|---|---|
| 2 | 56 |
| 3 | 288 |
| 4 | 1,568 |

A factor of about five per RM. Ten RMs would be in the tens of millions:
feasible but slow, and it would tell you nothing that 3 does not. Pick the
smallest model that can exhibit each interesting scenario.

## 4. Recovery

```tla
TMRecover ==
    /\ tmState = "crashed"
    /\ tmState' = "init"
    /\ UNCHANGED <<rmState, tmPrepared, msgs>>
```

with `CrashSpec` extended by `WF_vars(TMRecover)`, and crashes bounded (add
a counter) — otherwise crash/recover can loop for ever and no fairness
assumption on `TPNext` alone forces progress.

1. Yes, with bounded crashes: after the last recovery the protocol finishes
   as in the crash-free case.
2. Yes — and that should make you suspicious. The TM lost its votes, yet it
   can simply receive every `Prepared` message again, because `msgs` never
   forgets a message.
3. The "set, never removed" network gives you free, perfect retransmission.
   In a real system the RMs would have to *re-send* `Prepared` after noticing
   the TM restarted, and someone has to design that. A network model that is
   pessimistic about loss can be optimistic about redelivery. When recovery
   is what you are studying, model messages as consumed on receipt and make
   retransmission an explicit action.
