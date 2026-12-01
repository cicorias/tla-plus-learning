---------------------------- MODULE ApprovalGate ----------------------------
(***************************************************************************)
(* Module 12: human-in-the-loop approval. Sensitive tool calls must be     *)
(* shown to a human before they run. The question this spec answers:       *)
(* what exactly did the human approve - this call, or this kind of call?   *)
(***************************************************************************)

CONSTANTS
    Targets,        \* what a tool can be pointed at, e.g. {"tmp", "prod"}
    ApprovalScope   \* "call": an approval covers one exact call
                    \* "tool": an approval covers the tool from then on
                    \*         (the "always allow" button)

ASSUME ApprovalScope \in {"call", "tool"}

Tools     == {"read", "delete"}
Sensitive == {"delete"}

Calls  == [tool : Tools, target : Targets]
NoCall == [tool |-> "none", target |-> "none"]

VARIABLES
    phase,          \* "idle", "awaiting" (a human is looking) or "ready"
    pending,        \* the call the model has proposed, or NoCall
    reviewed,       \* the exact calls a human has looked at and approved
    allowedTools,   \* tools for which the harness holds an approval
    executed        \* the calls that have actually run

vars == <<phase, pending, reviewed, allowedTools, executed>>

TypeOK ==
    /\ phase \in {"idle", "awaiting", "ready"}
    /\ pending \in Calls \cup {NoCall}
    /\ reviewed \subseteq Calls
    /\ allowedTools \subseteq Tools
    /\ executed \subseteq Calls

Init ==
    /\ phase = "idle"
    /\ pending = NoCall
    /\ reviewed = {}
    /\ allowedTools = {}
    /\ executed = {}

\* The harness's notion of "already approved".
HasApproval(c) ==
    IF ApprovalScope = "call" THEN c \in reviewed
                              ELSE c.tool \in allowedTools

\* The model proposes any call it likes.
ModelProposes(c) ==
    /\ phase = "idle"
    /\ pending' = c
    /\ phase' = IF c.tool \in Sensitive /\ ~HasApproval(c) THEN "awaiting"
                                                           ELSE "ready"
    /\ UNCHANGED <<reviewed, allowedTools, executed>>

HumanApproves ==
    /\ phase = "awaiting"
    /\ reviewed' = reviewed \cup {pending}
    /\ allowedTools' = allowedTools \cup {pending.tool}
    /\ phase' = "ready"
    /\ UNCHANGED <<pending, executed>>

HumanDenies ==
    /\ phase = "awaiting"
    /\ pending' = NoCall
    /\ phase' = "idle"
    /\ UNCHANGED <<reviewed, allowedTools, executed>>

HarnessExecutes ==
    /\ phase = "ready"
    /\ executed' = executed \cup {pending}
    /\ pending' = NoCall
    /\ phase' = "idle"
    /\ UNCHANGED <<reviewed, allowedTools>>

Next ==
    \/ \E c \in Calls : ModelProposes(c)
    \/ HumanApproves
    \/ HumanDenies
    \/ HarnessExecutes

Spec == Init /\ [][Next]_vars

-----------------------------------------------------------------------------
\* Every sensitive call that ran is one a human actually looked at.
HumanSawEverySensitiveCall ==
    \A c \in executed : c.tool \in Sensitive => c \in reviewed

=============================================================================
