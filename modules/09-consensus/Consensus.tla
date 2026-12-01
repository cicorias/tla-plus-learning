----------------------------- MODULE Consensus ------------------------------
(***************************************************************************)
(* Module 09: WHAT consensus means, in six lines. A group must choose a    *)
(* single value. `chosen` starts empty and may be set once.                *)
(***************************************************************************)
EXTENDS Naturals, FiniteSets

CONSTANT Values

VARIABLE chosen

Init == chosen = {}

Next == chosen = {} /\ \E v \in Values : chosen' = {v}

Spec == Init /\ [][Next]_chosen

-----------------------------------------------------------------------------
TypeOK == chosen \subseteq Values

AtMostOne == Cardinality(chosen) <= 1

=============================================================================
