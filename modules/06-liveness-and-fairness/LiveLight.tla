----------------------------- MODULE LiveLight ------------------------------
(***************************************************************************)
(* Module 06: the traffic light from module 01, now with liveness.         *)
(* Safety says "nothing bad happens"; liveness says "something good        *)
(* eventually happens" - here, that the light does not stay red forever.   *)
(***************************************************************************)

VARIABLE light

Init == light = "red"

Next ==
    \/ light = "red"    /\ light' = "green"
    \/ light = "green"  /\ light' = "yellow"
    \/ light = "yellow" /\ light' = "red"

\* Allows stuttering forever: a light that is stuck on red satisfies Spec.
Spec == Init /\ [][Next]_light

\* Weak fairness: if a Next step stays possible, one must eventually happen.
FairSpec == Spec /\ WF_light(Next)

-----------------------------------------------------------------------------
EventuallyGreen == <>(light = "green")          \* at least once

GreenInfinitelyOften == []<>(light = "green")   \* again and again, forever

RedLeadsToGreen == (light = "red") ~> (light = "green")

\* False even with fairness: the light never settles on green.
EventuallyAlwaysGreen == <>[](light = "green")

=============================================================================
