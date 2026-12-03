# Module 07 homework

## 1. A forgetful server (45 min)

In a copy of `Payment.tla`, add an action `ServerCrash` after which the
server has forgotten which requests it has seen (`seen' = FALSE`). Bound the
number of crashes with a constant so the model stays finite.

1. With `Dedup = TRUE`, does `AtMostOnce` still hold? Explain the trace.
2. What does this tell you about where the set of processed idempotency keys
   must be stored — and about *when* it must be written, relative to
   charging the card?
3. Sketch (in words) what could go wrong if the server writes "seen" to disk
   first and then crashes before charging.

## 2. Out of order (60 min)

[`Replica.tla`](Replica.tla): a client writes the values 1, 2, 3 — in that
order — to a replica. The network can reorder and duplicate. The replica
applies each write as it arrives.

```sh
mise run tlc Replica.tla
```

1. Read the trace. Which failure mode does it use: reordering, duplication,
   or both?
2. Fix `Deliver` so that `Converged` holds. You may only change the replica
   (the receiver), not the network.
3. Your fix makes delivery of a write idempotent *and* order-insensitive.
   Which property of the "newest version wins" rule gives you each?
4. This spec identifies a write's version with its value. In a real system
   with two clients writing at once, what would you use as the version, and
   what new problem appears? (A paragraph. There is no single right answer;
   this is where vector clocks and consensus come from.)

## 3. Choose a network model (20 min)

For each system, which of the three network models from the lesson would
you start with, and why?

1. A leader-election protocol that must work over UDP.
2. A replication stream between two databases over one TCP connection.
3. A webhook sender that retries up to 5 times.
4. An LLM agent harness calling a "send email" tool over HTTP with a
   30-second timeout.

## Self-check

Explain why "exactly-once delivery" is impossible but "exactly-once effect"
is routine.
