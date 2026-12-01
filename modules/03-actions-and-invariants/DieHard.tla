------------------------------ MODULE DieHard -------------------------------
(***************************************************************************)
(* Module 03: the water-jug puzzle from the film Die Hard 3.               *)
(* You have a 3-gallon jug, a 5-gallon jug and a tap.                      *)
(* Measure out exactly 4 gallons.                                          *)
(***************************************************************************)
EXTENDS Naturals

VARIABLES small, big        \* gallons of water currently in each jug

TypeOK ==
    /\ small \in 0..3
    /\ big   \in 0..5

Init ==
    /\ small = 0
    /\ big   = 0

\* ---- Actions: each one describes one kind of step -----------------------
FillSmall  == small' = 3 /\ big' = big
FillBig    == big' = 5   /\ small' = small
EmptySmall == small' = 0 /\ big' = big
EmptyBig   == big' = 0   /\ small' = small

Min(m, n) == IF m < n THEN m ELSE n

SmallToBig ==
    LET poured == Min(small, 5 - big)       \* limited by the room left in big
    IN  /\ big'   = big + poured
        /\ small' = small - poured

BigToSmall ==
    LET poured == Min(big, 3 - small)
    IN  /\ small' = small + poured
        /\ big'   = big - poured

Next ==
    \/ FillSmall
    \/ FillBig
    \/ EmptySmall
    \/ EmptyBig
    \/ SmallToBig
    \/ BigToSmall

Spec == Init /\ [][Next]_<<small, big>>

-----------------------------------------------------------------------------
\* We *claim* the puzzle cannot be solved. TLC refutes the claim, and the
\* counterexample it prints is the solution. (See DieHard.solve.cfg.)
NotSolved == big /= 4

=============================================================================
