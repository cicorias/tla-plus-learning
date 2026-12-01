----------------------------- MODULE AgentLoop ------------------------------
(***************************************************************************)
(* Module 11: the agent loop. An LLM is asked what to do next; it either   *)
(* requests a tool call or says it is finished; the harness (ordinary      *)
(* code that we write) decides whether to run the tool; the result goes    *)
(* back to the model; repeat.                                              *)
(*                                                                         *)
(* The key modelling decision: we do not try to predict the model. It may  *)
(* request ANY tool at ANY time, forever. Whatever we prove therefore      *)
(* holds for every model, every prompt and every jailbreak.                *)
(***************************************************************************)
EXTENDS Naturals

CONSTANTS
    Tools,          \* every tool name the model might ask for
    Allowed,        \* the tools the harness is configured to run
    MaxSteps,       \* the step budget
    EnforceBudget   \* TRUE: the harness counts steps and stops at MaxSteps

ASSUME Allowed \subseteq Tools

NoTool == "none"

VARIABLES
    phase,          \* "thinking", "checking", "running", "done" or "stopped"
    request,        \* the tool the model has asked for, or NoTool
    steps,          \* tool requests made so far (counted by the harness)
    executed        \* the set of tools that have actually been run

vars == <<phase, request, steps, executed>>

TypeOK ==
    /\ phase \in {"thinking", "checking", "running", "done", "stopped"}
    /\ request \in Tools \cup {NoTool}
    /\ steps \in 0..MaxSteps
    /\ executed \subseteq Tools

Init ==
    /\ phase = "thinking"
    /\ request = NoTool
    /\ steps = 0
    /\ executed = {}

BudgetLeft == ~EnforceBudget \/ steps < MaxSteps

\* ---- The model: unconstrained -------------------------------------------
ModelRequestsTool(t) ==
    /\ phase = "thinking"
    /\ BudgetLeft
    /\ request' = t
    /\ steps' = IF EnforceBudget THEN steps + 1 ELSE steps
    /\ phase' = "checking"
    /\ UNCHANGED executed

ModelFinishes ==
    /\ phase = "thinking"
    /\ phase' = "done"
    /\ UNCHANGED <<request, steps, executed>>

\* ---- The harness: deterministic code under our control ------------------
HarnessRuns ==
    /\ phase = "checking"
    /\ request \in Allowed
    /\ executed' = executed \cup {request}
    /\ phase' = "running"
    /\ UNCHANGED <<request, steps>>

HarnessRejects ==                       \* "no such tool" goes back to the model
    /\ phase = "checking"
    /\ request \notin Allowed
    /\ request' = NoTool
    /\ phase' = "thinking"
    /\ UNCHANGED <<steps, executed>>

HarnessStops ==
    /\ phase = "thinking"
    /\ ~BudgetLeft
    /\ phase' = "stopped"
    /\ UNCHANGED <<request, steps, executed>>

\* ---- The tool ------------------------------------------------------------
ToolReturns ==                          \* a result or an error: same to us
    /\ phase = "running"
    /\ request' = NoTool
    /\ phase' = "thinking"
    /\ UNCHANGED <<steps, executed>>

Next ==
    \/ \E t \in Tools : ModelRequestsTool(t)
    \/ ModelFinishes
    \/ HarnessRuns
    \/ HarnessRejects
    \/ HarnessStops
    \/ ToolReturns

\* Fairness here means only: nothing hangs. The model API answers, tools
\* return, the harness runs. It says nothing about WHAT the model answers.
Spec == Init /\ [][Next]_vars /\ WF_vars(Next)

-----------------------------------------------------------------------------
\* Safety: the allowlist is enforced no matter what the model asks for.
OnlyAllowedToolsRun == executed \subseteq Allowed

\* Safety: the budget is respected.
WithinBudget == steps <= MaxSteps

\* Liveness: the loop always ends.
Terminates == <>(phase \in {"done", "stopped"})

=============================================================================
