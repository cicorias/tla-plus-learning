------------------------------ MODULE Counter -------------------------------
(***************************************************************************)
(* Module 05: the same lost-update bug as LostUpdate.tla, written in       *)
(* PlusCal. The algorithm lives in the comment below; `mise run pcal`      *)
(* translates it into the TLA+ that follows the algorithm.                 *)
(***************************************************************************)
EXTENDS Naturals, FiniteSets

CONSTANT Procs

(* --algorithm Counter
variables counter = 0;

process proc \in Procs
variables tmp = 0;
begin
  Read:
    tmp := counter;
  Write:
    counter := tmp + 1;
end process;

end algorithm; *)
\* BEGIN TRANSLATION
VARIABLES counter, pc, tmp

vars == << counter, pc, tmp >>

ProcSet == (Procs)

Init == (* Global variables *)
        /\ counter = 0
        (* Process proc *)
        /\ tmp = [self \in Procs |-> 0]
        /\ pc = [self \in ProcSet |-> "Read"]

Read(self) == /\ pc[self] = "Read"
              /\ tmp' = [tmp EXCEPT ![self] = counter]
              /\ pc' = [pc EXCEPT ![self] = "Write"]
              /\ UNCHANGED counter

Write(self) == /\ pc[self] = "Write"
               /\ counter' = tmp[self] + 1
               /\ pc' = [pc EXCEPT ![self] = "Done"]
               /\ tmp' = tmp

proc(self) == Read(self) \/ Write(self)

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

=============================================================================
