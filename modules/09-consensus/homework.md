# Module 09 homework

## 1. Half is not enough (20 min)

Before running: with 4 servers and "at least half" quorums, describe a
sequence of events that elects two leaders in term 1. Then:

```sh
mise run tlc LeaderElection.half.cfg
```

1. Compare TLC's trace with yours.
2. Change the config to 3 servers and keep `Quorums <- HalfQuorums`. Is
   there a violation? Why or why not? What about 5?

## 2. Break the voting rule (30 min)

In a copy of `LeaderElection.tla`, weaken `GrantVote` in each of these
ways, one at a time. Predict the result, then run.

1. Drop `votedFor[v] = None` from the equal-term case (a server may vote
   again in the same term).
2. Change `term[c] > term[v]` to `term[c] >= term[v]` and delete the
   equal-term disjunct.
3. In `LearnTerm`, do **not** reset `votedFor` to `None`.

For number 3, nothing breaks in the safety check. Has the protocol lost
anything? How would you find out? (You will do this properly in module 10.)

## 3. What must be durable? (30 min)

`Restart` keeps `term` and (optionally) `votedFor`.

1. Add a constant `PersistTerm`; when FALSE, `Restart(s)` resets `term[s]`
   to 0 while keeping `votedFor`. Does `OneLeaderPerTerm` hold?
2. Explain the trace. Why are a term and a vote meaningless without each
   other?

## 4. Paxos (60 min, stretch)

1. Run `Paxos.unsafe.cfg` and narrate the trace: which value is chosen in
   which ballot, and exactly which information did the second leader ignore?
2. In `Paxos.cfg`, set `Ballots = {0, 1, 2}`. How do the state count and the
   run time change?
3. In a copy, change `Phase1b` so that the acceptor replies even when
   `m.bal = maxBal[a]` (`>=` instead of `>`). Is anything violated? Why is
   `>` versus `>=` different in `Phase1b` and `Phase2b`?
4. `Phase2a` contains the guard "no 2a message for ballot b exists yet".
   Remove it. What breaks, and what real-world assumption does the guard
   stand for?

## Self-check

Without notes, give the argument for why two leaders cannot be elected in
the same term. It should take three sentences.
