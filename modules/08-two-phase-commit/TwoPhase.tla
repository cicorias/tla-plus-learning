------------------------------ MODULE TwoPhase ------------------------------
(***************************************************************************)
(* Module 08: HOW to commit a transaction across machines - the two-phase  *)
(* commit protocol. A transaction manager (TM) collects "Prepared"         *)
(* messages from the resource managers, then tells everyone to commit, or  *)
(* tells everyone to abort. (After Lamport's "Two-Phase Commit" spec.)     *)
(***************************************************************************)

CONSTANT RM

VARIABLES
    rmState,        \* rmState[r]: state of resource manager r
    tmState,        \* "init" until the TM has decided, then "done"
    tmPrepared,     \* the RMs from which the TM has received "Prepared"
    msgs            \* every message ever sent (messages are never removed,
                    \* so they can be received late, or more than once)

vars == <<rmState, tmState, tmPrepared, msgs>>

Messages == [type : {"Prepared"}, rm : RM] \cup [type : {"Commit", "Abort"}]

TPTypeOK ==
    /\ rmState \in [RM -> {"working", "prepared", "committed", "aborted"}]
    /\ tmState \in {"init", "done"}
    /\ tmPrepared \subseteq RM
    /\ msgs \subseteq Messages

TPInit ==
    /\ rmState = [r \in RM |-> "working"]
    /\ tmState = "init"
    /\ tmPrepared = {}
    /\ msgs = {}

\* ---- Transaction manager -------------------------------------------------
TMRcvPrepared(r) ==
    /\ tmState = "init"
    /\ [type |-> "Prepared", rm |-> r] \in msgs
    /\ tmPrepared' = tmPrepared \cup {r}
    /\ UNCHANGED <<rmState, tmState, msgs>>

TMCommit ==
    /\ tmState = "init"
    /\ tmPrepared = RM                          \* everyone has voted yes
    /\ tmState' = "done"
    /\ msgs' = msgs \cup {[type |-> "Commit"]}
    /\ UNCHANGED <<rmState, tmPrepared>>

TMAbort ==                                      \* e.g. the TM got tired of waiting
    /\ tmState = "init"
    /\ tmState' = "done"
    /\ msgs' = msgs \cup {[type |-> "Abort"]}
    /\ UNCHANGED <<rmState, tmPrepared>>

\* ---- Resource managers ---------------------------------------------------
RMPrepare(r) ==
    /\ rmState[r] = "working"
    /\ rmState' = [rmState EXCEPT ![r] = "prepared"]
    /\ msgs' = msgs \cup {[type |-> "Prepared", rm |-> r]}
    /\ UNCHANGED <<tmState, tmPrepared>>

RMChooseToAbort(r) ==                           \* allowed only before preparing
    /\ rmState[r] = "working"
    /\ rmState' = [rmState EXCEPT ![r] = "aborted"]
    /\ UNCHANGED <<tmState, tmPrepared, msgs>>

RMRcvCommitMsg(r) ==
    /\ [type |-> "Commit"] \in msgs
    /\ rmState' = [rmState EXCEPT ![r] = "committed"]
    /\ UNCHANGED <<tmState, tmPrepared, msgs>>

RMRcvAbortMsg(r) ==
    /\ [type |-> "Abort"] \in msgs
    /\ rmState' = [rmState EXCEPT ![r] = "aborted"]
    /\ UNCHANGED <<tmState, tmPrepared, msgs>>

TPNext ==
    \/ TMCommit
    \/ TMAbort
    \/ \E r \in RM :
        \/ TMRcvPrepared(r)
        \/ RMPrepare(r)
        \/ RMChooseToAbort(r)
        \/ RMRcvCommitMsg(r)
        \/ RMRcvAbortMsg(r)

TPSpec == TPInit /\ [][TPNext]_vars

\* The same, plus "the protocol keeps taking steps while it can".
TPFairSpec == TPSpec /\ WF_vars(TPNext)

-----------------------------------------------------------------------------
\* Refinement: every behaviour of two-phase commit, viewed through rmState
\* alone, is a behaviour allowed by the high-level spec TCommit.
TC == INSTANCE TCommit

Consistent == TC!TCConsistent
ImplementsTCommit == TC!TCSpec

\* Liveness: every resource manager eventually learns the outcome.
AllDecided == \A r \in RM : rmState[r] \in {"committed", "aborted"}
EventuallyAllDecided == <>AllDecided

=============================================================================
