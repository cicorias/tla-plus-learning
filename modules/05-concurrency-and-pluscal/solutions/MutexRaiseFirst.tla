--------------------------- MODULE MutexRaiseFirst --------------------------
(***************************************************************************)
(* Module 05 homework, part 2: raise the flag *before* checking the other  *)
(* one. Mutual exclusion now holds - but both processes can raise their    *)
(* flags and then wait for each other forever. TLC reports a deadlock.     *)
(***************************************************************************)
EXTENDS Naturals

Procs == {0, 1}

(* --algorithm MutexRaiseFirst
variables flag = [p \in Procs |-> FALSE];

process proc \in Procs
begin
  Loop:
    while TRUE do
      Raise:
        flag[self] := TRUE;
      Check:
        await ~flag[1 - self];
      CS:
        skip;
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
              /\ pc' = [pc EXCEPT ![self] = "Raise"]
              /\ flag' = flag

Raise(self) == /\ pc[self] = "Raise"
               /\ flag' = [flag EXCEPT ![self] = TRUE]
               /\ pc' = [pc EXCEPT ![self] = "Check"]

Check(self) == /\ pc[self] = "Check"
               /\ ~flag[1 - self]
               /\ pc' = [pc EXCEPT ![self] = "CS"]
               /\ flag' = flag

CS(self) == /\ pc[self] = "CS"
            /\ TRUE
            /\ pc' = [pc EXCEPT ![self] = "Lower"]
            /\ flag' = flag

Lower(self) == /\ pc[self] = "Lower"
               /\ flag' = [flag EXCEPT ![self] = FALSE]
               /\ pc' = [pc EXCEPT ![self] = "Loop"]

proc(self) == Loop(self) \/ Raise(self) \/ Check(self) \/ CS(self)
                 \/ Lower(self)

Next == (\E self \in Procs: proc(self))

Spec == Init /\ [][Next]_vars

\* END TRANSLATION

-----------------------------------------------------------------------------
MutualExclusion == ~(pc[0] = "CS" /\ pc[1] = "CS")

=============================================================================
