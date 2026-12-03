----------------------------- MODULE CostBudget -----------------------------
(***************************************************************************)
(* Module 11 homework: an agent with a spending limit. Each tool call      *)
(* costs money; the harness is supposed to keep total spend within Budget. *)
(* It does not. Find out why, then fix it (see homework.md).               *)
(***************************************************************************)
EXTENDS Naturals

CONSTANT Budget

Tools == {"search", "deep_research"}
Cost  == [t \in Tools |-> IF t = "search" THEN 1 ELSE 3]

VARIABLES
    phase,          \* "thinking", "running", "done" or "stopped"
    spent           \* money spent so far

vars == <<phase, spent>>

Init ==
    /\ phase = "thinking"
    /\ spent = 0

ModelCallsTool(t) ==
    /\ phase = "thinking"
    /\ spent < Budget                   \* the harness checks there is money left
    /\ spent' = spent + Cost[t]
    /\ phase' = "running"

ToolReturns ==
    /\ phase = "running"
    /\ phase' = "thinking"
    /\ UNCHANGED spent

ModelFinishes ==
    /\ phase = "thinking"
    /\ phase' = "done"
    /\ UNCHANGED spent

HarnessStops ==
    /\ phase = "thinking"
    /\ spent >= Budget
    /\ phase' = "stopped"
    /\ UNCHANGED spent

Next ==
    \/ \E t \in Tools : ModelCallsTool(t)
    \/ ToolReturns
    \/ ModelFinishes
    \/ HarnessStops

Spec == Init /\ [][Next]_vars /\ WF_vars(Next)

-----------------------------------------------------------------------------
WithinBudget == spent <= Budget

Terminates == <>(phase \in {"done", "stopped"})

=============================================================================
