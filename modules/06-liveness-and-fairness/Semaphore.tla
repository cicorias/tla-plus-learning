----------------------------- MODULE Semaphore ------------------------------
(***************************************************************************)
(* Module 06: weak versus strong fairness. Processes compete for one lock. *)
(* The lock is safe under any scheduling - but whether every process       *)
(* eventually gets it depends on how fair the scheduler is.                *)
(***************************************************************************)

CONSTANT Procs

VARIABLES
    pc,             \* pc[p] is "idle", "waiting" or "critical"
    free            \* TRUE when nobody holds the lock

vars == <<pc, free>>

TypeOK ==
    /\ pc \in [Procs -> {"idle", "waiting", "critical"}]
    /\ free \in BOOLEAN

Init ==
    /\ pc = [p \in Procs |-> "idle"]
    /\ free = TRUE

Request(p) ==
    /\ pc[p] = "idle"
    /\ pc' = [pc EXCEPT ![p] = "waiting"]
    /\ UNCHANGED free

Acquire(p) ==
    /\ pc[p] = "waiting"
    /\ free
    /\ free' = FALSE
    /\ pc' = [pc EXCEPT ![p] = "critical"]

Release(p) ==
    /\ pc[p] = "critical"
    /\ free' = TRUE
    /\ pc' = [pc EXCEPT ![p] = "idle"]

Next == \E p \in Procs : Request(p) \/ Acquire(p) \/ Release(p)

Spec == Init /\ [][Next]_vars

\* Nobody is obliged to Request. Whoever holds the lock must give it back.
\* The two specs differ only in how fair the scheduler is to Acquire.
WeakFairSpec ==
    Spec /\ \A p \in Procs : WF_vars(Release(p)) /\ WF_vars(Acquire(p))

StrongFairSpec ==
    Spec /\ \A p \in Procs : WF_vars(Release(p)) /\ SF_vars(Acquire(p))

-----------------------------------------------------------------------------
MutualExclusion ==
    \A p, q \in Procs : p /= q => ~(pc[p] = "critical" /\ pc[q] = "critical")

\* Liveness for the system as a whole: the lock does not sit unused.
SomeoneGetsIn ==
    (\E p \in Procs : pc[p] = "waiting") ~> (\E p \in Procs : pc[p] = "critical")

\* Liveness for each process: nobody waits forever.
NoStarvation ==
    \A p \in Procs : (pc[p] = "waiting") ~> (pc[p] = "critical")

=============================================================================
