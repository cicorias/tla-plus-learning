------------------------------ MODULE TCommit -------------------------------
(***************************************************************************)
(* Module 08: WHAT a transaction commit must achieve, with no mention of   *)
(* HOW. Several resource managers (RMs) - say, databases - take part in    *)
(* one transaction. Either all of them commit it or all of them abort it.  *)
(* (After Lamport's "Transaction Commit" specification.)                   *)
(***************************************************************************)

CONSTANT RM                 \* the set of resource managers

VARIABLE rmState            \* rmState[r] is the state of resource manager r

TCTypeOK == rmState \in [RM -> {"working", "prepared", "committed", "aborted"}]

TCInit == rmState = [r \in RM |-> "working"]

canCommit    == \A r \in RM : rmState[r] \in {"prepared", "committed"}
notCommitted == \A r \in RM : rmState[r] /= "committed"

Prepare(r) ==
    /\ rmState[r] = "working"
    /\ rmState' = [rmState EXCEPT ![r] = "prepared"]

Decide(r) ==
    \/ /\ rmState[r] = "prepared"
       /\ canCommit
       /\ rmState' = [rmState EXCEPT ![r] = "committed"]
    \/ /\ rmState[r] \in {"working", "prepared"}
       /\ notCommitted
       /\ rmState' = [rmState EXCEPT ![r] = "aborted"]

TCNext == \E r \in RM : Prepare(r) \/ Decide(r)

TCSpec == TCInit /\ [][TCNext]_rmState

-----------------------------------------------------------------------------
\* The one thing that must never happen: one RM commits, another aborts.
TCConsistent ==
    \A r1, r2 \in RM : ~(rmState[r1] = "aborted" /\ rmState[r2] = "committed")

=============================================================================
