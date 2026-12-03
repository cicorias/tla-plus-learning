------------------------------ MODULE Replica -------------------------------
(***************************************************************************)
(* Module 07 homework: a client writes the values 1, 2, ..., MaxVersion to *)
(* a replica, in that order. The network may deliver the writes in any     *)
(* order and may deliver the same write more than once.                    *)
(* Solution: the replica ignores writes older than what it already has.    *)
(***************************************************************************)
EXTENDS Naturals

CONSTANT MaxVersion

VARIABLES
    written,        \* client: the last value it has written (0 = none yet)
    network,        \* set of writes that have been sent
    delivered,      \* set of writes the replica has received at least once
    value           \* replica: its current value

vars == <<written, network, delivered, value>>

TypeOK ==
    /\ written \in 0..MaxVersion
    /\ network \subseteq 1..MaxVersion
    /\ delivered \subseteq 1..MaxVersion
    /\ value \in 0..MaxVersion

Init ==
    /\ written = 0
    /\ network = {}
    /\ delivered = {}
    /\ value = 0

Write ==
    /\ written < MaxVersion
    /\ written' = written + 1
    /\ network' = network \cup {written + 1}
    /\ UNCHANGED <<delivered, value>>

\* The message stays in `network`, so it can be delivered again (duplicate),
\* and any message in the set can be picked (reordering).
Deliver(w) ==
    /\ w \in network
    /\ value' = IF w > value THEN w ELSE value     \* newest version wins
    /\ delivered' = delivered \cup {w}
    /\ UNCHANGED <<written, network>>

Next == Write \/ \E w \in network : Deliver(w)

Spec == Init /\ [][Next]_vars

-----------------------------------------------------------------------------
\* Once every write has arrived, the replica holds the newest value.
Converged == delivered = 1..MaxVersion => value = MaxVersion

=============================================================================
