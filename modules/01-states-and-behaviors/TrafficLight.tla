---------------------------- MODULE TrafficLight ----------------------------
(***************************************************************************)
(* Module 01: the smallest useful specification.                           *)
(* One traffic light that cycles red -> green -> yellow -> red forever.    *)
(***************************************************************************)

VARIABLE light          \* the whole state of the system is this one value

Colors == {"red", "green", "yellow"}

\* Where the system may start.
Init == light = "red"

\* What one step may look like. light is the value now, light' the value next.
Next ==
    \/ light = "red"    /\ light' = "green"
    \/ light = "green"  /\ light' = "yellow"
    \/ light = "yellow" /\ light' = "red"

\* The specification: start in Init, then every step is a Next step
\* (or a step that leaves light unchanged - more on that in module 03).
Spec == Init /\ [][Next]_light

-----------------------------------------------------------------------------
\* A property we want to hold in every reachable state.
TypeOK == light \in Colors

=============================================================================
