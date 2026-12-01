---------------------------- MODULE CounterLock -----------------------------
(***************************************************************************)
(* Module 05: the counter again, now protected by a lock.                  *)
(* Everything under one label happens in a single atomic step, so          *)
(* "wait until the lock is free and take it" cannot be interrupted.        *)
(***************************************************************************)
EXTENDS Naturals, FiniteSets

CONSTANT Procs

(* --algorithm CounterLock
variables counter = 0, locked = FALSE;

process proc \in Procs
variables tmp = 0;
begin
  Acquire:
    await ~locked;
    locked := TRUE;
  Read:
    tmp := counter;
  Write:
    counter := tmp + 1;
  Release:
    locked := FALSE;
end process;

end algorithm; *)
\* BEGIN TRANSLATION
VARIABLES counter, locked, pc, tmp

vars == << counter, locked, pc, tmp >>

ProcSet == (Procs)

Init == (* Global variables *)
        /\ counter = 0
        /\ locked = FALSE
        (* Process proc *)
        /\ tmp = [self \in Procs |-> 0]
        /\ pc = [self \in ProcSet |-> "Acquire"]

Acquire(self) == /\ pc[self] = "Acquire"
                 /\ ~locked
                 /\ locked' = TRUE
                 /\ pc' = [pc EXCEPT ![self] = "Read"]
                 /\ UNCHANGED << counter, tmp >>

Read(self) == /\ pc[self] = "Read"
              /\ tmp' = [tmp EXCEPT ![self] = counter]
              /\ pc' = [pc EXCEPT ![self] = "Write"]
              /\ UNCHANGED << counter, locked >>

Write(self) == /\ pc[self] = "Write"
               /\ counter' = tmp[self] + 1
               /\ pc' = [pc EXCEPT ![self] = "Release"]
               /\ UNCHANGED << locked, tmp >>

Release(self) == /\ pc[self] = "Release"
                 /\ locked' = FALSE
                 /\ pc' = [pc EXCEPT ![self] = "Done"]
                 /\ UNCHANGED << counter, tmp >>

proc(self) == Acquire(self) \/ Read(self) \/ Write(self) \/ Release(self)

(* Allow infinite stuttering to prevent deadlock on termination. *)
Terminating == /\ \A self \in ProcSet: pc[self] = "Done"
               /\ UNCHANGED vars

Next == (\E self \in Procs: proc(self))
           \/ Terminating

Spec == Init /\ [][Next]_vars

Termination == <>(\A self \in ProcSet: pc[self] = "Done")

\* END TRANSLATION

-----------------------------------------------------------------------------
AllDone == \A p \in Procs : pc[p] = "Done"

NoLostUpdate == AllDone => counter = Cardinality(Procs)

\* At most one process is between Acquire and Release.
InCritical(p) == pc[p] \in {"Read", "Write", "Release"}
MutualExclusion == \A p, q \in Procs : p /= q => ~(InCritical(p) /\ InCritical(q))

=============================================================================
