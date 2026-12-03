----------------------------- MODULE SingleUse ------------------------------
(***************************************************************************)
(* Module 12 homework A: approvals are per exact call (good) - but how     *)
(* many times may an approved call run? The human who approved one refund  *)
(* did not approve five. Solution: executing a call consumes its approval.*)
(***************************************************************************)
EXTENDS Naturals

CONSTANTS Customers, MaxSteps

Calls  == [tool : {"refund"}, target : Customers]
NoCall == [tool |-> "none", target |-> "none"]

VARIABLES
    phase,          \* "idle", "awaiting" or "ready"
    pending,        \* the proposed call, or NoCall
    approved,       \* calls for which the harness holds an approval
    grants,         \* grants[c]: how many times a human approved call c
    runs,           \* runs[c]: how many times call c has executed
    steps

vars == <<phase, pending, approved, grants, runs, steps>>

Init ==
    /\ phase = "idle"
    /\ pending = NoCall
    /\ approved = {}
    /\ grants = [c \in Calls |-> 0]
    /\ runs = [c \in Calls |-> 0]
    /\ steps = 0

ModelProposes(c) ==
    /\ phase = "idle"
    /\ steps < MaxSteps
    /\ steps' = steps + 1
    /\ pending' = c
    /\ phase' = IF c \in approved THEN "ready" ELSE "awaiting"
    /\ UNCHANGED <<approved, grants, runs>>

HumanApproves ==
    /\ phase = "awaiting"
    /\ approved' = approved \cup {pending}
    /\ grants' = [grants EXCEPT ![pending] = @ + 1]
    /\ phase' = "ready"
    /\ UNCHANGED <<pending, runs, steps>>

HumanDenies ==
    /\ phase = "awaiting"
    /\ pending' = NoCall
    /\ phase' = "idle"
    /\ UNCHANGED <<approved, grants, runs, steps>>

HarnessExecutes ==
    /\ phase = "ready"
    /\ runs' = [runs EXCEPT ![pending] = @ + 1]
    /\ approved' = approved \ {pending}           \* the approval is used up
    /\ pending' = NoCall
    /\ phase' = "idle"
    /\ UNCHANGED <<grants, steps>>

Next ==
    \/ \E c \in Calls : ModelProposes(c)
    \/ HumanApproves
    \/ HumanDenies
    \/ HarnessExecutes

Spec == Init /\ [][Next]_vars

-----------------------------------------------------------------------------
\* A call never runs more often than a human approved it.
OneRunPerApproval == \A c \in Calls : runs[c] <= grants[c]

=============================================================================
