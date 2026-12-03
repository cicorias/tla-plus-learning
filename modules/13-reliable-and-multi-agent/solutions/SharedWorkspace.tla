-------------------------- MODULE SharedWorkspace ---------------------------
(***************************************************************************)
(* Module 13 homework: several coding agents edit the same file. Each one  *)
(* reads the file, thinks for a while, then writes back the file with its  *)
(* own edit added. We model the file's content as the set of agents whose  *)
(* edits it contains. Solution: optimistic concurrency - a write only     *)
(* succeeds if the file is still at the version that was read; otherwise   *)
(* the agent reads again and retries.                                      *)
(***************************************************************************)
EXTENDS Naturals

CONSTANT Agents

VARIABLES
    file,           \* the set of agents whose edit is in the file
    version,        \* bumped on every write
    snapshot,       \* snapshot[a]: the content agent a read
    readVersion,    \* readVersion[a]: the version agent a read
    pc              \* pc[a]: "read", "write" or "done"

vars == <<file, version, snapshot, readVersion, pc>>

Init ==
    /\ file = {}
    /\ version = 0
    /\ snapshot = [a \in Agents |-> {}]
    /\ readVersion = [a \in Agents |-> 0]
    /\ pc = [a \in Agents |-> "read"]

Read(a) ==
    /\ pc[a] = "read"
    /\ snapshot' = [snapshot EXCEPT ![a] = file]
    /\ readVersion' = [readVersion EXCEPT ![a] = version]
    /\ pc' = [pc EXCEPT ![a] = "write"]
    /\ UNCHANGED <<file, version>>

\* Compare-and-swap: the check and the write are one atomic step.
Write(a) ==
    /\ pc[a] = "write"
    /\ version = readVersion[a]
    /\ file' = snapshot[a] \cup {a}
    /\ version' = version + 1
    /\ pc' = [pc EXCEPT ![a] = "done"]
    /\ UNCHANGED <<snapshot, readVersion>>

\* Somebody else wrote first: throw the stale snapshot away and re-read.
Conflict(a) ==
    /\ pc[a] = "write"
    /\ version /= readVersion[a]
    /\ pc' = [pc EXCEPT ![a] = "read"]
    /\ UNCHANGED <<file, version, snapshot, readVersion>>

Step(a) == Read(a) \/ Write(a) \/ Conflict(a)

Next == \E a \in Agents : Step(a)

Spec == Init /\ [][Next]_vars /\ \A a \in Agents : WF_vars(Step(a))

-----------------------------------------------------------------------------
AllDone == \A a \in Agents : pc[a] = "done"

NoLostEdits == AllDone => file = Agents

EventuallyAllDone == <>AllDone

=============================================================================
