----------------------------- MODULE ParkingLot -----------------------------
(***************************************************************************)
(* Module 04 homework solution: a car park with numbered spots and a       *)
(* first-come-first-served queue at the barrier.                           *)
(***************************************************************************)
EXTENDS Naturals, Sequences, FiniteSets

CONSTANTS Cars, Spots

Empty == "empty"            \* marks a spot with no car in it

VARIABLES
    spot,                   \* spot[s] is the car in spot s, or Empty
    waiting                 \* sequence of cars queueing at the barrier

vars == <<spot, waiting>>

Parked  == {spot[s] : s \in Spots} \ {Empty}
InQueue == {waiting[i] : i \in 1..Len(waiting)}

TypeOK ==
    /\ spot \in [Spots -> Cars \cup {Empty}]
    /\ waiting \in Seq(Cars)

Init ==
    /\ spot = [s \in Spots |-> Empty]
    /\ waiting = <<>>

Arrive(c) ==
    /\ c \notin Parked
    /\ c \notin InQueue
    /\ waiting' = Append(waiting, c)
    /\ UNCHANGED spot

Park(s) ==
    /\ waiting /= <<>>
    /\ spot[s] = Empty
    /\ spot' = [spot EXCEPT ![s] = Head(waiting)]
    /\ waiting' = Tail(waiting)

Leave(s) ==
    /\ spot[s] /= Empty
    /\ spot' = [spot EXCEPT ![s] = Empty]
    /\ UNCHANGED waiting

Next ==
    \/ \E c \in Cars : Arrive(c)
    \/ \E s \in Spots : Park(s) \/ Leave(s)

Spec == Init /\ [][Next]_vars

-----------------------------------------------------------------------------
\* No car is in two spots at once.
NoDoubleParking ==
    \A s1, s2 \in Spots : (s1 /= s2 /\ spot[s1] /= Empty) => spot[s1] /= spot[s2]

\* No car is both parked and queueing.
ParkedOrWaiting == Parked \cap InQueue = {}

\* No car appears twice in the queue.
NoQueueJumping ==
    \A i, j \in 1..Len(waiting) : i /= j => waiting[i] /= waiting[j]

=============================================================================
