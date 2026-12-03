------------------------------ MODULE Peterson ------------------------------
(***************************************************************************)
(* Module 05 homework, part 3: Peterson's algorithm. Raise your flag, then *)
(* politely give the other process the turn. You enter when the other      *)
(* flag is down or the turn has come back to you.                          *)
(***************************************************************************)
EXTENDS Naturals

Procs == {0, 1}

(* --algorithm Peterson
variables flag = [p \in Procs |-> FALSE], turn = 0;

fair process proc \in Procs
begin
  Loop:
    while TRUE do
      Raise:
        flag[self] := TRUE;
      Yield:
        turn := 1 - self;
      Wait:
        await ~flag[1 - self] \/ turn = self;
      CS:
        skip;
      Lower:
        flag[self] := FALSE;
    end while;
end process;

end algorithm; *)
\* BEGIN TRANSLATION
VARIABLES flag, turn, pc

vars == << flag, turn, pc >>

ProcSet == (Procs)

Init == (* Global variables *)
        /\ flag = [p \in Procs |-> FALSE]
        /\ turn = 0
        /\ pc = [self \in ProcSet |-> "Loop"]

Loop(self) == /\ pc[self] = "Loop"
              /\ pc' = [pc EXCEPT ![self] = "Raise"]
              /\ UNCHANGED << flag, turn >>

Raise(self) == /\ pc[self] = "Raise"
               /\ flag' = [flag EXCEPT ![self] = TRUE]
               /\ pc' = [pc EXCEPT ![self] = "Yield"]
               /\ turn' = turn

Yield(self) == /\ pc[self] = "Yield"
               /\ turn' = 1 - self
               /\ pc' = [pc EXCEPT ![self] = "Wait"]
               /\ flag' = flag

Wait(self) == /\ pc[self] = "Wait"
              /\ ~flag[1 - self] \/ turn = self
              /\ pc' = [pc EXCEPT ![self] = "CS"]
              /\ UNCHANGED << flag, turn >>

CS(self) == /\ pc[self] = "CS"
            /\ TRUE
            /\ pc' = [pc EXCEPT ![self] = "Lower"]
            /\ UNCHANGED << flag, turn >>

Lower(self) == /\ pc[self] = "Lower"
               /\ flag' = [flag EXCEPT ![self] = FALSE]
               /\ pc' = [pc EXCEPT ![self] = "Loop"]
               /\ turn' = turn

proc(self) == Loop(self) \/ Raise(self) \/ Yield(self) \/ Wait(self)
                 \/ CS(self) \/ Lower(self)

Next == (\E self \in Procs: proc(self))

Spec == /\ Init /\ [][Next]_vars
        /\ \A self \in Procs : WF_vars(proc(self))

\* END TRANSLATION

-----------------------------------------------------------------------------
MutualExclusion == ~(pc[0] = "CS" /\ pc[1] = "CS")

\* Used in module 06: a process that starts trying always gets in.
NoStarvation == \A p \in Procs : (pc[p] = "Raise") ~> (pc[p] = "CS")

=============================================================================
