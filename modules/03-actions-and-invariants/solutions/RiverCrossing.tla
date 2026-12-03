--------------------------- MODULE RiverCrossing ----------------------------
(***************************************************************************)
(* Module 03 homework solution: the farmer, the wolf, the goat and the     *)
(* cabbage. The boat carries the farmer plus at most one passenger. Left   *)
(* alone, the wolf eats the goat and the goat eats the cabbage.            *)
(***************************************************************************)

VARIABLES farmer, wolf, goat, cabbage       \* which bank each one is on

vars == <<farmer, wolf, goat, cabbage>>

Banks == {"left", "right"}

Other(bank) == IF bank = "left" THEN "right" ELSE "left"

TypeOK ==
    /\ farmer  \in Banks
    /\ wolf    \in Banks
    /\ goat    \in Banks
    /\ cabbage \in Banks

\* Nothing gets eaten: whenever two of them share a bank, the farmer is there.
NothingEaten ==
    /\ (wolf = goat    => farmer = goat)
    /\ (goat = cabbage => farmer = goat)

Init ==
    /\ farmer  = "left"
    /\ wolf    = "left"
    /\ goat    = "left"
    /\ cabbage = "left"

CrossAlone ==
    /\ farmer' = Other(farmer)
    /\ UNCHANGED <<wolf, goat, cabbage>>

TakeWolf ==
    /\ wolf = farmer                        \* guard: the wolf is on our bank
    /\ farmer' = Other(farmer)
    /\ wolf'   = Other(wolf)
    /\ UNCHANGED <<goat, cabbage>>

TakeGoat ==
    /\ goat = farmer
    /\ farmer' = Other(farmer)
    /\ goat'   = Other(goat)
    /\ UNCHANGED <<wolf, cabbage>>

TakeCabbage ==
    /\ cabbage = farmer
    /\ farmer'  = Other(farmer)
    /\ cabbage' = Other(cabbage)
    /\ UNCHANGED <<wolf, goat>>

\* The farmer only makes moves that leave everyone safe. NothingEaten' is
\* NothingEaten evaluated in the *next* state.
Next ==
    /\ CrossAlone \/ TakeWolf \/ TakeGoat \/ TakeCabbage
    /\ NothingEaten'

Spec == Init /\ [][Next]_vars

-----------------------------------------------------------------------------
\* Claim "it cannot be done"; TLC's counterexample is the 7-crossing answer.
NotSolved == ~(farmer = "right" /\ wolf = "right" /\ goat = "right" /\ cabbage = "right")

=============================================================================
