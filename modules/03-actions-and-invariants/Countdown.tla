----------------------------- MODULE Countdown ------------------------------
(***************************************************************************)
(* Module 03: a system that stops. Is stopping a bug? TLC calls a state    *)
(* with no possible next step a deadlock and reports it unless told not to.*)
(***************************************************************************)
EXTENDS Naturals

VARIABLE n

Init == n = 3

Tick == n > 0 /\ n' = n - 1     \* n > 0 is the guard (enabling condition)

Next == Tick

Spec == Init /\ [][Next]_n

TypeOK == n \in 0..3

=============================================================================
