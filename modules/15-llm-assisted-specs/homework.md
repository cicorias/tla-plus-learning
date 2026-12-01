# Module 15 homework

## 1. Audit the draft (60 min)

[`LeaseLockDraft.tla`](LeaseLockDraft.tla) and its config pass TLC. There
are **three** independent reasons the result means nothing. Find them using
the review checklist, in this order, writing down the evidence for each.

1. *Size and shape.* Look at the config and the state count.
2. *Reachability.* For each invariant of the form `A => B`, write a witness
   for `A`. For the scenario the prompt cares about — "the lease expires
   while the client is still writing" — write a witness.
3. *Honesty of the model.* List every guard of every action. Which one is
   a courtesy the environment is assumed to extend?

For each flaw, classify it using the "seven ways" table.

## 2. Repair the model (45 min)

Make a copy called `LeaseLock.tla` and fix the three flaws **without
changing the design** — you are making the model honest, not making the
lock correct.

Run TLC with two clients. You should now get a genuine violation of
`MutualExclusion`. Narrate the trace as a production incident: who did
what, and why did nobody notice?

## 3. Repair the design (90 min)

Leases alone cannot give mutual exclusion, because a client can outlive
its lease without knowing (a long garbage-collection pause, a suspended
VM, a slow network). The standard remedy is a **fencing token**:

- the lock service numbers its leases 1, 2, 3, …;
- a client sends its lease's number with every write;
- storage remembers the highest number it has seen and rejects any write
  carrying a lower one.

Write `LeaseLockFencing.tla`.

1. What property can you actually prove? (Not "only one client believes it
   holds the lease" — check that as a witness and watch it fail.) State the
   property in terms of what storage **accepts**.
2. Check it with fencing on, and — with a boolean constant — with fencing
   off.
3. You will need a history variable and a bound. Which, and why?
4. Relate the fencing token to the `term` of module 09's leader election.

## 4. Do it for real (60 min, optional but recommended)

Give an LLM of your choice this prompt, verbatim:

> Write a TLA+ specification of a rate limiter that allows each client at
> most 3 requests per window, with windows that reset periodically.
> Include a TLC config and verify that no client ever exceeds its limit.

Then audit what comes back with the checklist. Typical findings: a window
reset that only fires when convenient, a single client, an invariant that
is the guard restated, and a counter that makes the state space infinite.
Write a second prompt, using this module's advice, that produces something
better, and compare.

## Self-check

Recite four of the seven ways a spec can be green for the wrong reason,
and for each, the one-line check that exposes it.
