------------------------------ MODULE JobQueue ------------------------------
(***************************************************************************)
(* Module 10: a pool of workers takes jobs from a queue. A worker runs one *)
(* job at a time; if it crashes, its job goes back on the queue.           *)
(*                                                                         *)
(* Homework solution: the typo in DoneJobsReleased is fixed ("done", not   *)
(* "complete"), and Finish now releases the worker.                        *)
(***************************************************************************)
EXTENDS Naturals, TLC

CONSTANTS Workers, Jobs

NoOwner == "nobody"

VARIABLES
    status,         \* status[j]: "queued", "running" or "done"
    owner,          \* owner[j]: the worker running job j, or NoOwner
    attempts        \* attempts[j]: how many times job j has been started

vars == <<status, owner, attempts>>

TypeOK ==
    /\ status \in [Jobs -> {"queued", "running", "done"}]
    /\ owner \in [Jobs -> Workers \cup {NoOwner}]
    /\ attempts \in [Jobs -> Nat]

Init ==
    /\ status = [j \in Jobs |-> "queued"]
    /\ owner = [j \in Jobs |-> NoOwner]
    /\ attempts = [j \in Jobs |-> 0]

IsFree(w) == \A j \in Jobs : owner[j] /= w

Claim(w, j) ==
    /\ status[j] = "queued"
    /\ IsFree(w)
    /\ status' = [status EXCEPT ![j] = "running"]
    /\ owner' = [owner EXCEPT ![j] = w]
    /\ attempts' = [attempts EXCEPT ![j] = @ + 1]

Finish(w, j) ==
    /\ status[j] = "running"
    /\ owner[j] = w
    /\ status' = [status EXCEPT ![j] = "done"]
    /\ owner' = [owner EXCEPT ![j] = NoOwner]
    /\ UNCHANGED attempts

Crash(w, j) ==
    /\ status[j] = "running"
    /\ owner[j] = w
    /\ status' = [status EXCEPT ![j] = "queued"]
    /\ owner' = [owner EXCEPT ![j] = NoOwner]
    /\ UNCHANGED attempts

Next == \E w \in Workers, j \in Jobs : Claim(w, j) \/ Finish(w, j) \/ Crash(w, j)

Spec == Init /\ [][Next]_vars

-----------------------------------------------------------------------------
\* ---- Invariants ----------------------------------------------------------
OneJobPerWorker ==
    \A j, k \in Jobs : (j /= k /\ owner[j] /= NoOwner) => owner[j] /= owner[k]

\* A finished job no longer ties up a worker.
DoneJobsReleased ==
    \A j \in Jobs : status[j] = "done" => owner[j] = NoOwner

\* ---- Witness (we WANT TLC to find a violation) ---------------------------
AllDone == \A j \in Jobs : status[j] = "done"
NeverAllDone == ~AllDone

\* ---- Keeping the model finite and small ----------------------------------
\* attempts grows without bound (crash, retry, crash, ...). A state
\* constraint tells TLC not to explore beyond states that violate it.
AttemptsBounded == \A j \in Jobs : attempts[j] <= 2

WorkerSymmetry == Permutations(Workers)

=============================================================================
