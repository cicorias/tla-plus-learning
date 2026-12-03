# Module 09 — Consensus

> **Part II** · about 5 hours · prerequisite: [module 08](../08-two-phase-commit/README.md)

## Overview

Two-phase commit needs *every* participant and blocks if the coordinator
dies. **Consensus** protocols get a group to agree on one value while
tolerating the failure of any minority — coordinator included. They are the
foundation of replicated databases, lock services and cluster managers.

This module builds the idea in three steps: the problem in six lines; a
Raft-style leader election you can fully understand; and, as a stretch,
Lamport's Paxos with a refinement proof that it solves the six-line problem.

## You will learn

- The consensus problem, stated as a spec
- **Quorums**, and why "more than half" is the magic number
- **Terms** (also called ballots, epochs or rounds): logical time for leaders
- Why a server must write its vote to disk before answering
- How to override a definition from the config file
- (Stretch) How to read the Paxos spec

## The problem

[`Consensus.tla`](Consensus.tla), in full:

```tla
VARIABLE chosen

Init == chosen = {}
Next == chosen = {} /\ \E v \in Values : chosen' = {v}
Spec == Init /\ [][Next]_chosen
```

A value may be chosen once. After that, nothing changes. Like `TCommit` in
module 08 this is the *what*: no servers, no messages, no failures.
Everything else in this module is the *how*.

## Quorums

2PC waits for **all** participants, so one dead machine stops everything.
Consensus waits for a **quorum**, usually any majority:

```tla
Quorums == {Q \in SUBSET Servers : 2 * Cardinality(Q) > Cardinality(Servers)}
```

Two facts make majorities work.

1. **Any two majorities overlap** in at least one server. (You proved this
   in the module 02 homework.) So if a majority agreed to X and a majority
   agreed to Y, some server agreed to both — and that server can be made to
   refuse the contradiction.
2. **A majority survives the loss of a minority.** With 5 servers, any 3
   form a quorum, so 2 may be down.

Every consensus protocol is an elaborate way of exploiting fact 1.

## Leader election

Most practical systems reach consensus through a **leader**: elect one
server, and let it make the decisions. So the first problem is choosing a
leader safely. [`LeaderElection.tla`](LeaderElection.tla) is the election
part of the Raft protocol, simplified.

### Terms

Time is divided into numbered **terms**. Each term has at most one leader.
Any server that suspects the leader is gone can start a new, higher term and
stand for election. Terms are a logical clock: nobody needs synchronised
watches, they only need to compare numbers.

### State

```tla
VARIABLES
    term,       \* term[s]: the latest term server s has seen
    role,       \* role[s]: "follower", "candidate" or "leader"
    votedFor,   \* votedFor[s]: who s voted for in term[s], or None
    votes       \* votes[s]: the servers that have granted s their vote
```

### Actions

```tla
Timeout(s) ==                           \* no leader heard from: stand for election
    /\ role[s] /= "leader"
    /\ term[s] < MaxTerm
    /\ term' = [term EXCEPT ![s] = @ + 1]
    /\ role' = [role EXCEPT ![s] = "candidate"]
    /\ votedFor' = [votedFor EXCEPT ![s] = s]
    /\ votes' = [votes EXCEPT ![s] = {s}]

GrantVote(v, c) ==                      \* v votes for candidate c
    /\ v /= c
    /\ role[c] = "candidate"
    /\ \/ term[c] > term[v]
       \/ term[c] = term[v] /\ votedFor[v] = None
    /\ term' = [term EXCEPT ![v] = term[c]]
    /\ role' = [role EXCEPT ![v] = "follower"]
    /\ votedFor' = [votedFor EXCEPT ![v] = c]
    /\ votes' = [votes EXCEPT ![c] = @ \cup {v}]

BecomeLeader(c) ==
    /\ role[c] = "candidate"
    /\ votes[c] \in Quorums
    /\ role' = [role EXCEPT ![c] = "leader"]
    /\ UNCHANGED <<term, votedFor, votes>>
```

The crucial rule is inside `GrantVote`: **one vote per server per term**. A
server votes if the candidate's term is newer than anything it has seen, or
it is the same term and it has not voted yet.

Two modelling notes:

- `GrantVote` collapses "c sends a request, v receives it, v replies, c
  receives the reply" into one step. That is a deliberate simplification:
  it keeps the spec small enough to read in one sitting, at the cost of not
  exploring message delays in the middle of a vote. A production-grade spec
  would use a `msgs` set as in module 08. Knowing which simplifications you
  have made is part of the craft (module 10).
- `MaxTerm` exists only to keep the model finite.

### The property

```tla
OneLeaderPerTerm ==
    \A s, t \in Servers :
        (role[s] = "leader" /\ role[t] = "leader" /\ term[s] = term[t]) => s = t
```

Read it carefully for what it does **not** say. It does not say there is
only one leader at a time. An old leader that has been partitioned away may
go on believing it is leader of term 1 while the rest of the cluster is in
term 3 with a new leader. That is unavoidable — nobody can tell it — and
harmless, provided everything the old leader tries to do is tagged with its
stale term and rejected. "At most one leader per term, and higher terms
win" is the real guarantee. (Module 15 revisits this as *fencing tokens*.)

```sh
cd modules/09-consensus
mise run tlc LeaderElection.tla
```

Why does it hold? Suppose two servers both won term 7. Each had votes from a
majority. Majorities overlap, so some server voted for both in term 7 —
which the one-vote-per-term rule forbids.

## The bug that needs a disk

Servers crash and restart. What must survive?

```tla
Restart(s) ==
    /\ role' = [role EXCEPT ![s] = "follower"]
    /\ votes' = [votes EXCEPT ![s] = {}]
    /\ votedFor' = IF PersistVotes THEN votedFor
                                   ELSE [votedFor EXCEPT ![s] = None]
    /\ UNCHANGED term
```

```sh
mise run tlc LeaderElection.amnesia.cfg       # PersistVotes = FALSE
```

```
State 2: <Timeout>       s1 starts term 1, votes for itself
State 3: <Timeout>       s2 starts term 1, votes for itself
State 4: <GrantVote>     s3 votes for s1
State 5: <BecomeLeader>  s1 is leader of term 1  (votes: s1, s3)
State 6: <Restart>       s3 restarts and forgets its vote
State 7: <GrantVote>     s3 votes for s2 - in the same term
State 8: <BecomeLeader>  s2 is leader of term 1  (votes: s2, s3)
```

Two leaders in term 1. The overlap argument relied on s3 remembering, and
s3 forgot. This is why real implementations write `term` and `votedFor` to
stable storage and *flush* before replying to a vote request — a line of
code that looks like a pointless performance cost until you have seen this
trace.

## Changing a definition from the config

What if a quorum were "at least half" instead of "more than half"? The spec
defines a deliberately wrong alternative:

```tla
HalfQuorums == {Q \in SUBSET Servers : 2 * Cardinality(Q) >= Cardinality(Servers)}
```

and [`LeaderElection.half.cfg`](LeaderElection.half.cfg) swaps it in without
touching the module:

```
CONSTANTS
    Servers = {"s1", "s2", "s3", "s4"}
    Quorums <- HalfQuorums
```

`Name <- OtherName` in a config replaces a definition for that model. With
four servers, {s1, s3} and {s2, s4} are both "quorums" and do not overlap.
TLC produces the split vote. It is a handy way to ask "what if?".

## Stretch: Paxos

[`Paxos.tla`](Paxos.tla) is single-decree Paxos: choosing one value. It is
dense, and worth an unhurried hour. Raft and Paxos solve the same problem
with the same core idea; Paxos shows it in its barest form.

**Ballots** are terms. Each ballot has a leader, and runs in two phases.

| Phase | Message | Meaning |
|---|---|---|
| 1a | leader → acceptors | "Will you take part in ballot b?" |
| 1b | acceptor → leader | "Yes: I promise to ignore ballots below b. The last vote I cast was (ballot, value), or none." |
| 2a | leader → acceptors | "Then please vote for value v in ballot b." |
| 2b | acceptor → leader | "Voted for v in ballot b." |

A value is **chosen** when a quorum has sent 2b for the same ballot and
value:

```tla
chosen ==
    {v \in Values :
        \E b \in Ballots, Q \in Quorums :
            \A a \in Q : [type |-> "2b", acc |-> a, bal |-> b, val |-> v] \in msgs}
```

All the subtlety is in phase 2a — what value may the leader propose?

```tla
Phase2a(b, v) ==
    /\ ~\E m \in msgs : m.type = "2a" /\ m.bal = b
    /\ \E Q \in Quorums :
        LET promises == {m \in msgs : m.type = "1b" /\ m.acc \in Q /\ m.bal = b}
            voted    == {m \in promises : m.mbal >= 0}
        IN  /\ \A a \in Q : \E m \in promises : m.acc = a
            /\ \/ voted = {}
               \/ \E m \in voted :
                    /\ m.mval = v
                    /\ \A other \in voted : m.mbal >= other.mbal
    /\ Send([type |-> "2a", bal |-> b, val |-> v])
    /\ UNCHANGED <<maxBal, maxVBal, maxVal>>
```

In words: collect promises from a quorum. If none of them has voted before,
propose anything. Otherwise you **must** propose the value from the
highest-numbered earlier vote. Why: if a value was already chosen in an
earlier ballot, a quorum voted for it; your quorum of promises overlaps that
quorum; so at least one promise reports it — and the rule forces you to
carry it forward. A new leader cannot overturn a decision it does not know
about, because it is obliged to find out first.

The spec ends with the refinement, using the *definition* `chosen` above as
the mapping to `Consensus`'s variable of the same name:

```tla
C == INSTANCE Consensus
ImplementsConsensus == C!Spec
```

```sh
mise run tlc Paxos.tla
mise run tlc Paxos.unsafe.cfg       # a leader that ignores phase 1: two values chosen
```

### What about liveness?

Neither spec here claims the election or the choice ever *completes*, and
that is no accident. Two candidates can keep timing out and outbidding each
other for ever. A famous theorem (Fischer, Lynch and Paterson, 1985) says no
deterministic protocol can guarantee consensus terminates in an
asynchronous system where even one process may crash. Real systems get
liveness in practice from randomised timeouts and from the network usually
behaving. Consensus protocols are designed to be **always safe, and live
when the system is stable**.

## Checkpoints

<details><summary>With 5 servers, how many can fail while elections still succeed? With 6?</summary>

5 servers: a quorum is 3, so 2 may fail. 6 servers: a quorum is 4, so still
only 2 may fail. An even-sized cluster buys no extra fault tolerance, which
is why clusters have 3, 5 or 7 members.

</details>

<details><summary>Can two servers be leader at the same moment without violating OneLeaderPerTerm?</summary>

Yes, in different terms. The old one simply has not learned of the newer
term yet. Safety comes from followers rejecting anything stamped with the
older term.

</details>

<details><summary>In Paxos, why may a leader choose freely when no promise reports an earlier vote?</summary>

If a value had been chosen in an earlier ballot, a quorum voted for it, and
any quorum of promises would include at least one of those voters. No report
from a whole quorum means nothing was chosen — and those acceptors have now
promised not to vote in the earlier ballots, so nothing will be.

</details>

## Key takeaways

- Consensus = choose one value, once. It tolerates a failed minority because
  it needs only a quorum.
- Any two majorities overlap; every safety argument rests on that.
- Terms / ballots order leaders without clocks. One vote per server per
  term; higher terms win.
- State that safety depends on must be durable *before* it is acted on.
- Safety always; liveness only when the system is stable.

**Next:** [homework](homework.md), [quiz](quiz.md), then
[module 10](../10-model-checking-craft/README.md).
