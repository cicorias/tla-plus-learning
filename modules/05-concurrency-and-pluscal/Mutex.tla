------------------------------- MODULE Mutex --------------------------------
(***************************************************************************)
(* Module 05 homework: a first attempt at mutual exclusion without a       *)
(* built-in lock. Each process raises a flag while it is in its critical   *)
(* section, and only enters when the other flag is down. It is broken.     *)
(***************************************************************************)
EXTENDS Naturals

Procs == {0, 1}

(* --algorithm Mutex
variables flag = [p \in Procs |-> FALSE];

process proc \in Procs
begin
  Loop:
    while TRUE do
      Check:
        await ~flag[1 - self];          \* wait until the other flag is down
      Raise:
        flag[self] := TRUE;
      CS:
        skip;                           \* the critical section
      Lower:
        flag[self] := FALSE;
    end while;
end process;

end algorithm; *)
\* BEGIN TRANSLATION
VARIABLES flag, pc

vars == << flag, pc >>

ProcSet == (Procs)

Init == (* Global variables *)
        /\ flag = [p \in Procs |-> FALSE]
        /\ pc = [self \in ProcSet |-> "Loop"]

Loop(self) == /\ pc[self] = "Loop"
              /\ pc' = [pc EXCEPT ![self] = "Check"]
              /\ flag' = flag

Check(self) == /\ pc[self] = "Check"
               /\ ~flag[1 - self]
               /\ pc' = [pc EXCEPT ![self] = "Raise"]
               /\ flag' = flag

Raise(self) == /\ pc[self] = "Raise"
               /\ flag' = [flag EXCEPT ![self] = TRUE]
               /\ pc' = [pc EXCEPT ![self] = "CS"]

CS(self) == /\ pc[self] = "CS"
            /\ TRUE
            /\ pc' = [pc EXCEPT ![self] = "Lower"]
            /\ flag' = flag

Lower(self) == /\ pc[self] = "Lower"
               /\ flag' = [flag EXCEPT ![self] = FALSE]
               /\ pc' = [pc EXCEPT ![self] = "Loop"]

proc(self) == Loop(self) \/ Check(self) \/ Raise(self) \/ CS(self)
                 \/ Lower(self)

Next == (\E self \in Procs: proc(self))

Spec == Init /\ [][Next]_vars

\* END TRANSLATION

-----------------------------------------------------------------------------
MutualExclusion == ~(pc[0] = "CS" /\ pc[1] = "CS")

=============================================================================
