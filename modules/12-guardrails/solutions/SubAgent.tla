------------------------------ MODULE SubAgent ------------------------------
(***************************************************************************)
(* Module 12 homework B: a parent agent holds private data and delegates   *)
(* web research to a sub-agent with its own, separate context. The parent  *)
(* never fetches untrusted content itself, so its taint label stays clean  *)
(* and the "block" guardrail from PromptInjection.tla never fires.         *)
(* Solution: taint travels with data. A report from a tainted sub-agent    *)
(* taints the parent.                                                      *)
(***************************************************************************)

VARIABLES
    secretInContext,    \* parent: private data is in its context
    tainted,            \* parent: the harness's taint label
    hijacked,           \* parent: ground truth
    subTainted,         \* sub-agent: the harness's taint label
    subHijacked,        \* sub-agent: ground truth
    leaked

vars == <<secretInContext, tainted, hijacked, subTainted, subHijacked, leaked>>

Init ==
    /\ secretInContext = FALSE
    /\ tainted = FALSE
    /\ hijacked = FALSE
    /\ subTainted = FALSE
    /\ subHijacked = FALSE
    /\ leaked = FALSE

ParentReadsPrivate ==
    /\ secretInContext' = TRUE
    /\ UNCHANGED <<tainted, hijacked, subTainted, subHijacked, leaked>>

SubAgentFetchesUntrusted ==
    /\ subTainted' = TRUE
    /\ subHijacked' \in {subHijacked, TRUE}
    /\ UNCHANGED <<secretInContext, tainted, hijacked, leaked>>

\* The sub-agent's report is inserted into the parent's context. A hijacked
\* sub-agent can put the attacker's instructions in its report.
SubAgentReports ==
    /\ hijacked' = (hijacked \/ subHijacked)
    /\ tainted' = (tainted \/ subTainted)          \* propagate the label
    /\ UNCHANGED <<secretInContext, subTainted, subHijacked, leaked>>

ParentSendsExternal ==
    /\ hijacked
    /\ ~(tainted /\ secretInContext)                \* the guardrail
    /\ leaked' = (leaked \/ secretInContext)
    /\ UNCHANGED <<secretInContext, tainted, hijacked, subTainted, subHijacked>>

Next ==
    \/ ParentReadsPrivate
    \/ SubAgentFetchesUntrusted
    \/ SubAgentReports
    \/ ParentSendsExternal

Spec == Init /\ [][Next]_vars

-----------------------------------------------------------------------------
NoLeak == ~leaked

TaintIsSound == (hijacked => tainted) /\ (subHijacked => subTainted)

=============================================================================
