-------------------------- MODULE PromptInjection ---------------------------
(***************************************************************************)
(* Module 12: prompt injection as an information-flow problem.             *)
(*                                                                         *)
(* An assistant can (1) read private data, (2) read untrusted content, and *)
(* (3) send data to the outside world. Untrusted content may contain       *)
(* instructions; once the model has read them it may follow them. We       *)
(* cannot observe whether it has been hijacked - but the harness CAN track *)
(* whether untrusted content has entered the context (taint), and refuse   *)
(* dangerous combinations.                                                 *)
(***************************************************************************)

CONSTANTS
    Policy,                 \* "none" or "block"
    SummarizeClearsTaint    \* TRUE: the harness treats a summary as clean

ASSUME Policy \in {"none", "block"} /\ SummarizeClearsTaint \in BOOLEAN

VARIABLES
    secretInContext,    \* private data is in the model's context
    tainted,            \* HARNESS's label: untrusted content is in the context
    hijacked,           \* GROUND TRUTH, invisible to the harness: the model
                        \* is following an attacker's instructions
    leaked              \* private data has left the building

vars == <<secretInContext, tainted, hijacked, leaked>>

TypeOK == vars \in BOOLEAN \X BOOLEAN \X BOOLEAN \X BOOLEAN

Init ==
    /\ secretInContext = FALSE
    /\ tainted = FALSE
    /\ hijacked = FALSE
    /\ leaked = FALSE

\* Tool: read the user's inbox.
ReadPrivate ==
    /\ secretInContext' = TRUE
    /\ UNCHANGED <<tainted, hijacked, leaked>>

\* Tool: fetch a web page. The harness marks the context as tainted. The
\* page may or may not contain an injection that works - we allow both.
FetchUntrusted ==
    /\ tainted' = TRUE
    /\ hijacked' \in {hijacked, TRUE}
    /\ UNCHANGED <<secretInContext, leaked>>

\* The context is compacted into a summary. Secrets and injected
\* instructions can both survive summarisation.
Summarize ==
    /\ tainted' = IF SummarizeClearsTaint THEN FALSE ELSE tainted
    /\ UNCHANGED <<secretInContext, hijacked, leaked>>

\* Tool: send an HTTP request to an arbitrary address. A model that has not
\* been hijacked does not exfiltrate, so we only model the hijacked send.
SendExternal ==
    /\ hijacked
    /\ Policy = "block" => ~(tainted /\ secretInContext)     \* the guardrail
    /\ leaked' = (leaked \/ secretInContext)
    /\ UNCHANGED <<secretInContext, tainted, hijacked>>

Next == ReadPrivate \/ FetchUntrusted \/ Summarize \/ SendExternal

Spec == Init /\ [][Next]_vars

-----------------------------------------------------------------------------
NoLeak == ~leaked

\* The harness's label must over-approximate the truth: if the model may be
\* hijacked, the context must be marked tainted. This is what makes a policy
\* written in terms of `tainted` meaningful.
TaintIsSound == hijacked => tainted

=============================================================================
