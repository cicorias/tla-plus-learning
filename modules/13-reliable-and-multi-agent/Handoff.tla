------------------------------ MODULE Handoff -------------------------------
(***************************************************************************)
(* Module 13: multi-agent handoffs. Whoever owns the task may do the work  *)
(* or pass the task to another agent ("this looks like one for billing").  *)
(* Each decision is made by an LLM, so we assume nothing about it.         *)
(* Does the task ever get done?                                            *)
(***************************************************************************)
EXTENDS Naturals

CONSTANTS
    Agents,
    MaxHandoffs,
    LimitHandoffs   \* TRUE: the harness refuses handoffs beyond MaxHandoffs

VARIABLES
    owner,          \* the agent that currently holds the task
    done,           \* TRUE once somebody has done the work
    handoffs        \* handoffs so far (counted by the harness)

vars == <<owner, done, handoffs>>

TypeOK ==
    /\ owner \in Agents
    /\ done \in BOOLEAN
    /\ handoffs \in 0..MaxHandoffs

Init ==
    /\ owner \in Agents
    /\ done = FALSE
    /\ handoffs = 0

Complete(a) ==
    /\ ~done
    /\ owner = a
    /\ done' = TRUE
    /\ UNCHANGED <<owner, handoffs>>

HandOff(a, b) ==
    /\ ~done
    /\ owner = a
    /\ a /= b
    /\ LimitHandoffs => handoffs < MaxHandoffs
    /\ owner' = b
    /\ handoffs' = IF LimitHandoffs THEN handoffs + 1 ELSE handoffs
    /\ UNCHANGED done

Next == \E a \in Agents : Complete(a) \/ \E b \in Agents : HandOff(a, b)

\* A defensible assumption: the system keeps taking steps (nothing hangs).
Spec == Init /\ [][Next]_vars /\ WF_vars(Next)

\* An INDEFENSIBLE assumption: every agent that is offered the task again
\* and again will eventually choose to do it. Strong fairness on an LLM's
\* decision turns "we hope" into "we assume", and the check goes green.
WishfulSpec == Init /\ [][Next]_vars /\ \A a \in Agents : SF_vars(Complete(a))

-----------------------------------------------------------------------------
EventuallyDone == <>done

=============================================================================
