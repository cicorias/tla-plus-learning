# Module 15 — solutions

## 1. The audit

**Flaw 1 — the model is too small** (failure 1). The config has
`Clients = {"c1"}`. With one client, `MutualExclusion` cannot be violated
by any protocol whatever. Evidence: 2 distinct states.

**Flaw 2 — a vacuous invariant** (failure 2).

```tla
NoWriteAfterExpiry == \A c \in Clients : (holder = "expired" /\ c \in writing) => FALSE
```

`holder` is a client or `"none"`; it is never `"expired"`. Witness for the
antecedent: check `holder /= "expired"` as an invariant — it *holds*, so
the antecedent is unreachable and the invariant can never fail. It looks
like the most important property in the file and checks nothing.

**Flaw 3 — an over-constrained fault** (failure 3).

```tla
Expire ==
    /\ holder /= None
    /\ holder \notin writing        \* <-- time waits for the client
    /\ holder' = None
```

The lease only expires once the holder has stopped writing. But `Acquire`
adds the client to `writing` and only `Release` removes it — and `Release`
also frees the lease. So `Expire` is **never enabled**. Witness: "the
lease is free while somebody is writing", `~(holder = None /\ writing /= {})`,
holds as an invariant even with two clients. The one scenario the prompt
was about cannot occur in the model.

Note how the flaws shield each other. Fix only the config (two clients) and
the spec still passes, because of flaw 3. A reviewer who stops at the first
finding leaves reassured.

## 2. An honest model

[`LeaseLock.tla`](LeaseLock.tla):

```sh
mise run tlc solutions/LeaseLock.cfg              # MutualExclusion violated
mise run tlc solutions/LeaseLock.witness.cfg      # the scenario is reachable
```

```
State 2: <Acquire>   holder = "c2"     writing = {"c2"}
State 3: <Expire>    holder = "none"   writing = {"c2"}
State 4: <Acquire>   holder = "c1"     writing = {"c1", "c2"}
```

As an incident: c2 took the lease and began a long write. It stalled — a
GC pause — for longer than the lease. The lock service, correctly, expired
the lease and granted it to c1. c2 woke up, *checked nothing*, and carried
on writing. Both wrote. Every component behaved as designed; c2's last
check of its lease was true when made and false when used. Check-then-act,
with a clock in the gap.

## 3. Fencing

[`LeaseLockFencing.tla`](LeaseLockFencing.tla):

```sh
mise run tlc solutions/LeaseLockFencing.cfg            # NoStaleWrites holds
mise run tlc solutions/LeaseLockFencing.nofence.cfg    # ...and fails without fencing
mise run tlc solutions/LeaseLockFencing.believers.cfg  # two believers: still possible
```

1. ```tla
   NoStaleWrites ==
       \A i, j \in 1..Len(accepted) : i < j => accepted[i] <= accepted[j]
   ```

   "Once storage has accepted a write from a newer lease, it never again
   accepts one from an older lease." Fencing does not stop two clients
   *believing* they hold the lease (`OneBeliever` fails) — nothing can,
   without synchronised clocks. It makes the stale believer harmless, by
   moving the check to the one place that sees every write.
2. With `Fencing = FALSE` the trace is: c1 acquires token 1; expiry; c2
   acquires token 2 and writes; c1 wakes up and writes with token 1;
   `accepted = <<2, 1>>`.
3. The history variable `accepted` (the property is about the *order* of
   past events) and a bound on it (`CONSTRAINT FewWrites`), because a
   sequence that grows with every write makes the state space infinite.
   `MaxToken` bounds the number of leases for the same reason.
4. They are the same idea. A term is a fencing token for leadership: a
   deposed leader may go on believing, but everything it sends carries a
   stale term and is rejected. "A monotonically increasing number, checked
   by the receiver" is the general cure for acting on stale authority — and
   module 12's single-use approval is a close cousin.

## 4. Doing it for real

Results vary with the model. What matters is your audit trail. A prompt
that tends to produce a better draft:

> Requirements (fixed; do not change them):
> R1. In any window, the server accepts at most 3 requests per client.
> R2. A request is rejected only if R1 would otherwise be violated.
>
> Write a TLA+ spec with at least 2 clients. The window reset must be able
> to happen at any time, including between a client's check and its
> request. Bound the model with a constant for the number of windows, not
> with a CONSTRAINT. State R1 and R2 in terms of a history variable
> recording accepted and rejected requests, not in terms of the limiter's
> counter. List every assumption. For each action give a witness config;
> for each invariant give a one-line mutation that must make it fail.

Note R2: without it, a limiter that rejects everything satisfies R1. A
requirement list with only "never" properties is failure-mode-ready.
