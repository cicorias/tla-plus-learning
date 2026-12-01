---------------------------- MODULE TwoPhaseCrash ---------------------------
(***************************************************************************)
(* Module 08: two-phase commit when the transaction manager can crash.     *)
(* Safety survives. Liveness does not: resource managers that have         *)
(* prepared are stuck, holding their locks, until the TM comes back.       *)
(* This is the famous "blocking" weakness of two-phase commit.             *)
(***************************************************************************)
EXTENDS TwoPhase

TMCrash ==
    /\ tmState = "init"
    /\ tmState' = "crashed"
    /\ UNCHANGED <<rmState, tmPrepared, msgs>>

CrashNext == TPNext \/ TMCrash

\* Fairness for the protocol's own steps only: a crash is never *required*.
CrashSpec == TPInit /\ [][CrashNext]_vars /\ WF_vars(TPNext)

=============================================================================
