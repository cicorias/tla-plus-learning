-------------------------- MODULE SharedWorkspace ---------------------------
(***************************************************************************)
(* Module 13 homework: several coding agents edit the same file. Each one  *)
(* reads the file, thinks for a while, then writes back the file with its  *)
(* own edit added. We model the file's content as the set of agents whose  *)
(* edits it contains. Edits get lost. Fix it (see homework.md).            *)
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

Write(a) ==
    /\ pc[a] = "write"
    /\ file' = snapshot[a] \cup {a}
    /\ version' = version + 1
    /\ pc' = [pc EXCEPT ![a] = "done"]
    /\ UNCHANGED <<snapshot, readVersion>>

Next == \E a \in Agents : Read(a) \/ Write(a)

Spec == Init /\ [][Next]_vars /\ \A a \in Agents : WF_vars(Read(a) \/ Write(a))

-----------------------------------------------------------------------------
AllDone == \A a \in Agents : pc[a] = "done"

NoLostEdits == AllDone => file = Agents

EventuallyAllDone == <>AllDone

=============================================================================
