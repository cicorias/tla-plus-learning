# Module 07 — solutions

## 1. A forgetful server

```tla
ServerCrash ==
    /\ crashes < MaxCrashes
    /\ crashes' = crashes + 1
    /\ seen' = FALSE
    /\ UNCHANGED <<sends, confirmed, requests, replies, charges>>
```

1. No. The server handles the request (charge 1, `seen = TRUE`), crashes
   (`seen = FALSE`), and handles the retry as if it were new (charge 2).
2. The record of processed keys must be **durable**, and it must be written
   **atomically with the effect** — in the same database transaction as the
   charge, if the charge is a local database write.
3. Record first, then crash before charging: the retry finds the key and is
   treated as a duplicate, so the customer is told "paid" and never charged.
   Charge first, then crash before recording: double charge. Neither order
   is safe; only atomicity is. When the effect lives in *another* system
   (a card network), you cannot have one transaction — you pass the
   idempotency key onward and rely on that system to deduplicate. Module 13
   picks this up.

## 2. Out of order

1. Reordering is enough: with `MaxVersion = 3`, deliver 2, 3, then 1 — the
   replica ends on 1. Duplication gives a second route: deliver 1, 2, 3 and
   then 1 again.
2. [`Replica.tla`](Replica.tla):

   ```tla
   /\ value' = IF w > value THEN w ELSE value
   ```

3. The rule computes a **maximum**. Taking a maximum is *idempotent*
   (max(a, a) = a), so duplicates are harmless, and *commutative* and
   *associative* (order does not matter), so reordering is harmless. Data
   types built so that merging has those three properties are called CRDTs.
4. With several writers there is no shared counter, so "newest" needs a
   definition: a timestamp from each client's clock (clocks disagree; a
   client with a fast clock wins for ever), a per-client counter paired with
   a client id (a total order, but one that may not match real-time order),
   or version vectors (which detect that two writes were concurrent and
   force someone to resolve the conflict). Or avoid the question by routing
   all writes through one leader, which needs leader election — module 09.

## 3. Choosing a network model

1. **Set, never removed.** UDP loses, duplicates and reorders; the set model
   gives all three for free.
2. **Sequence.** TCP delivers in order without duplicates within one
   connection. Add a "connection reset" action that empties the queue, or
   the model will be more optimistic than reality.
3. **Counter / bag** with a send bound of 6. The number of copies in flight
   is the thing being reasoned about.
4. **Counter / bag**, as in `Payment.tla`: one request, possible retries,
   lost request versus lost reply. The timeout is an action that may fire at
   any moment while waiting.
