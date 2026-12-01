----------------------------- MODULE LostUpdate -----------------------------
(***************************************************************************)
(* Module 05: two processes each add 1 to a shared counter by reading it   *)
(* and then writing back the value plus one. Written in plain TLA+ so you  *)
(* can see how concurrency is modelled: a program counter per process and  *)
(* a Next action that lets any one process take a step (interleaving).     *)
(***************************************************************************)
EXTENDS Naturals, FiniteSets

CONSTANT Procs

VARIABLES
    counter,        \* the shared counter
    tmp,            \* tmp[p]: the value process p read
    pc              \* pc[p]: what process p does next

vars == <<counter, tmp, pc>>

TypeOK ==
    /\ counter \in Nat
    /\ tmp \in [Procs -> Nat]
    /\ pc \in [Procs -> {"read", "write", "done"}]

Init ==
    /\ counter = 0
    /\ tmp = [p \in Procs |-> 0]
    /\ pc = [p \in Procs |-> "read"]

Read(p) ==
    /\ pc[p] = "read"
    /\ tmp' = [tmp EXCEPT ![p] = counter]
    /\ pc' = [pc EXCEPT ![p] = "write"]
    /\ UNCHANGED counter

Write(p) ==
    /\ pc[p] = "write"
    /\ counter' = tmp[p] + 1
    /\ pc' = [pc EXCEPT ![p] = "done"]
    /\ UNCHANGED tmp

AllDone == \A p \in Procs : pc[p] = "done"

\* When everyone has finished the system just sits there (no deadlock).
Finished == AllDone /\ UNCHANGED vars

Next ==
    \/ \E p \in Procs : Read(p) \/ Write(p)
    \/ Finished

Spec == Init /\ [][Next]_vars

-----------------------------------------------------------------------------
\* Every increment counts.
NoLostUpdate == AllDone => counter = Cardinality(Procs)

=============================================================================
