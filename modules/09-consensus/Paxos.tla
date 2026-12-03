------------------------------- MODULE Paxos --------------------------------
(***************************************************************************)
(* Module 09 (stretch): single-decree Paxos - HOW a group of acceptors     *)
(* chooses one value although messages can be lost, delayed, duplicated    *)
(* and reordered, and any minority of acceptors can stop.                  *)
(* (After Lamport's "Paxos" specification from the TLA+ examples.)         *)
(***************************************************************************)
EXTENDS Integers, FiniteSets

CONSTANTS
    Acceptors,      \* the servers that vote
    Values,         \* the values that may be proposed
    Ballots         \* ballot (round) numbers, e.g. 0..2

None == "none"

Quorums == {Q \in SUBSET Acceptors : 2 * Cardinality(Q) > Cardinality(Acceptors)}

VARIABLES
    maxBal,         \* maxBal[a]: highest ballot a has promised to take part in
    maxVBal,        \* maxVBal[a]: highest ballot in which a has voted (-1: none)
    maxVal,         \* maxVal[a]: the value a voted for in ballot maxVBal[a]
    msgs            \* every message ever sent

vars == <<maxBal, maxVBal, maxVal, msgs>>

Messages ==
         [type : {"1a"}, bal : Ballots]
    \cup [type : {"1b"}, acc : Acceptors, bal : Ballots,
          mbal : Ballots \cup {-1}, mval : Values \cup {None}]
    \cup [type : {"2a"}, bal : Ballots, val : Values]
    \cup [type : {"2b"}, acc : Acceptors, bal : Ballots, val : Values]

TypeOK ==
    /\ maxBal \in [Acceptors -> Ballots \cup {-1}]
    /\ maxVBal \in [Acceptors -> Ballots \cup {-1}]
    /\ maxVal \in [Acceptors -> Values \cup {None}]
    /\ msgs \subseteq Messages

Init ==
    /\ maxBal = [a \in Acceptors |-> -1]
    /\ maxVBal = [a \in Acceptors |-> -1]
    /\ maxVal = [a \in Acceptors |-> None]
    /\ msgs = {}

Send(m) == msgs' = msgs \cup {m}

\* Phase 1a: the leader of ballot b asks everyone to take part in it.
Phase1a(b) ==
    /\ Send([type |-> "1a", bal |-> b])
    /\ UNCHANGED <<maxBal, maxVBal, maxVal>>

\* Phase 1b: acceptor a promises to ignore older ballots, and reports the
\* last vote it cast (if any).
Phase1b(a) ==
    \E m \in msgs :
        /\ m.type = "1a"
        /\ m.bal > maxBal[a]
        /\ maxBal' = [maxBal EXCEPT ![a] = m.bal]
        /\ Send([type |-> "1b", acc |-> a, bal |-> m.bal,
                 mbal |-> maxVBal[a], mval |-> maxVal[a]])
        /\ UNCHANGED <<maxVBal, maxVal>>

\* Phase 2a: with promises from a quorum, the leader of ballot b proposes a
\* value. It is free to choose only if nobody in the quorum has voted yet;
\* otherwise it MUST propose the value of the highest-ballot vote reported.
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

\* WRONG on purpose, for the homework: the leader ignores what it was told
\* in phase 1 and always proposes whatever it likes.
Phase2aUnsafe(b, v) ==
    /\ ~\E m \in msgs : m.type = "2a" /\ m.bal = b
    /\ \E Q \in Quorums :
        \A a \in Q : \E m \in msgs : m.type = "1b" /\ m.acc = a /\ m.bal = b
    /\ Send([type |-> "2a", bal |-> b, val |-> v])
    /\ UNCHANGED <<maxBal, maxVBal, maxVal>>

\* Phase 2b: acceptor a votes for the proposal unless it has promised not to.
Phase2b(a) ==
    \E m \in msgs :
        /\ m.type = "2a"
        /\ m.bal >= maxBal[a]
        /\ maxBal' = [maxBal EXCEPT ![a] = m.bal]
        /\ maxVBal' = [maxVBal EXCEPT ![a] = m.bal]
        /\ maxVal' = [maxVal EXCEPT ![a] = m.val]
        /\ Send([type |-> "2b", acc |-> a, bal |-> m.bal, val |-> m.val])

Next ==
    \/ \E b \in Ballots : Phase1a(b) \/ \E v \in Values : Phase2a(b, v)
    \/ \E a \in Acceptors : Phase1b(a) \/ Phase2b(a)

Spec == Init /\ [][Next]_vars

-----------------------------------------------------------------------------
\* A value is chosen once a quorum has voted for it in the same ballot.
chosen ==
    {v \in Values :
        \E b \in Ballots, Q \in Quorums :
            \A a \in Q : [type |-> "2b", acc |-> a, bal |-> b, val |-> v] \in msgs}

Agreement == Cardinality(chosen) <= 1

\* Refinement: Paxos, viewed through `chosen`, is a behaviour of Consensus.
C == INSTANCE Consensus
ImplementsConsensus == C!Spec

=============================================================================
