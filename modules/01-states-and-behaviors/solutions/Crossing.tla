------------------------------ MODULE Crossing ------------------------------
(***************************************************************************)
(* Module 01 homework: a road with a traffic light for cars and a signal   *)
(* for pedestrians. Solution: cars may only leave red while nobody is     *)
(* walking (see the first line of Next).                                   *)
(***************************************************************************)

VARIABLES car, ped

Init == car = "red" /\ ped = "dont_walk"

Next ==
    \/ car = "red" /\ ped = "dont_walk" /\ car' = "green" /\ ped' = ped
    \/ car = "green"  /\ car' = "yellow" /\ ped' = ped
    \/ car = "yellow" /\ car' = "red"    /\ ped' = ped
    \/ car = "red" /\ ped = "dont_walk" /\ ped' = "walk"      /\ car' = car
    \/ ped = "walk"                     /\ ped' = "dont_walk" /\ car' = car

Spec == Init /\ [][Next]_<<car, ped>>

-----------------------------------------------------------------------------
TypeOK ==
    /\ car \in {"red", "green", "yellow"}
    /\ ped \in {"walk", "dont_walk"}

\* Pedestrians may only walk while the cars have a red light.
Safe == ped = "walk" => car = "red"

=============================================================================
