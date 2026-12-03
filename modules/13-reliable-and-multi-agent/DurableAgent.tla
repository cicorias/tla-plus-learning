---------------------------- MODULE DurableAgent ----------------------------
(***************************************************************************)
(* Module 13: an agent workflow that survives crashes. One step of the     *)
(* workflow calls a tool with a real-world side effect - issuing a refund. *)
(* The orchestrator records finished steps in a durable log and, after a   *)
(* crash, resumes from the log. This is module 07's double charge again,   *)
(* wearing an agent costume.                                               *)
(***************************************************************************)
EXTENDS Naturals

CONSTANTS
    MaxCrashes,         \* bound on crashes, to keep the model finite
    UseIdempotencyKey   \* TRUE: the tool ignores a key it has seen before

VARIABLES
    phase,          \* orchestrator memory (lost in a crash):
                    \*   "start", "called" or "finished"
    logged,         \* durable log: TRUE once the step is recorded as done
    refunds,        \* the outside world: refunds actually issued
    keySeen,        \* the tool's memory of the idempotency key
    crashes

vars == <<phase, logged, refunds, keySeen, crashes>>

TypeOK ==
    /\ phase \in {"start", "called", "finished"}
    /\ logged \in BOOLEAN
    /\ refunds \in 0..(MaxCrashes + 1)
    /\ keySeen \in BOOLEAN
    /\ crashes \in 0..MaxCrashes

Init ==
    /\ phase = "start"
    /\ logged = FALSE
    /\ refunds = 0
    /\ keySeen = FALSE
    /\ crashes = 0

\* The step has not been logged, so run it. The key is derived from durable
\* facts (workflow id + step number), so a re-run sends the SAME key.
CallTool ==
    /\ phase = "start"
    /\ ~logged
    /\ refunds' = IF UseIdempotencyKey /\ keySeen THEN refunds ELSE refunds + 1
    /\ keySeen' = TRUE
    /\ phase' = "called"
    /\ UNCHANGED <<logged, crashes>>

Checkpoint ==
    /\ phase = "called"
    /\ logged' = TRUE
    /\ phase' = "finished"
    /\ UNCHANGED <<refunds, keySeen, crashes>>

\* After a restart the log says the step is done: skip it.
SkipLoggedStep ==
    /\ phase = "start"
    /\ logged
    /\ phase' = "finished"
    /\ UNCHANGED <<logged, refunds, keySeen, crashes>>

\* The process dies and restarts. Memory is lost; the log, the tool and the
\* outside world are not.
Crash ==
    /\ crashes < MaxCrashes
    /\ crashes' = crashes + 1
    /\ phase' = "start"
    /\ UNCHANGED <<logged, refunds, keySeen>>

Next == CallTool \/ Checkpoint \/ SkipLoggedStep \/ Crash

Spec ==
    /\ Init /\ [][Next]_vars
    /\ WF_vars(CallTool) /\ WF_vars(Checkpoint) /\ WF_vars(SkipLoggedStep)

-----------------------------------------------------------------------------
AtMostOneRefund == refunds <= 1

FinishedMeansRefunded == phase = "finished" => refunds = 1

EventuallyFinished == <>[](phase = "finished")

=============================================================================
