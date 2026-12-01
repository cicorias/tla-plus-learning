----------------------------- MODULE LeaseLock ------------------------------
(***************************************************************************)
(* Module 15 homework solution, step 1: an honest model of the same        *)
(* design. Three things changed from LeaseLockDraft:                       *)
(*   1. The model has two clients (LeaseLock.cfg). One client cannot       *)
(*      violate mutual exclusion, whatever the protocol.                   *)
(*   2. Expire no longer waits for the holder to stop writing. Time does   *)
(*      not ask permission: a client can stall (GC pause, slow network)    *)
(*      past its lease without noticing.                                   *)
(*   3. The vacuous invariant is gone. `holder` is never "expired", so     *)
(*      NoWriteAfterExpiry could not fail.                                 *)
(* With an honest model TLC finds the bug in the DESIGN in four steps.     *)
(***************************************************************************)

CONSTANT Clients

None == "none"

VARIABLES holder, writing

vars == <<holder, writing>>

TypeOK ==
    /\ holder \in Clients \cup {None}
    /\ writing \subseteq Clients

Init ==
    /\ holder = None
    /\ writing = {}

Acquire(c) ==
    /\ holder = None
    /\ holder' = c
    /\ writing' = writing \cup {c}

\* A client stops writing. If it still holds the lease, it gives it back.
Release(c) ==
    /\ c \in writing
    /\ writing' = writing \ {c}
    /\ holder' = IF holder = c THEN None ELSE holder

\* The lease times out - whether or not the holder is still writing.
Expire ==
    /\ holder /= None
    /\ holder' = None
    /\ UNCHANGED writing

Next == Expire \/ \E c \in Clients : Acquire(c) \/ Release(c)

Spec == Init /\ [][Next]_vars

-----------------------------------------------------------------------------
MutualExclusion == \A c1, c2 \in writing : c1 = c2

\* Witnesses (each expected to be violated): the interesting states exist.
NeverWriting == writing = {}
NeverExpiresWhileWriting == ~(holder = None /\ writing /= {})

=============================================================================
