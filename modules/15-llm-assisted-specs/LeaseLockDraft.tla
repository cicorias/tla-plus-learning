--------------------------- MODULE LeaseLockDraft ---------------------------
(***************************************************************************)
(* Module 15: a spec "drafted by an AI assistant" from this prompt:        *)
(*                                                                         *)
(*   Clients take turns writing to shared storage. To write, a client      *)
(*   must hold a lease from the lock service. A lease expires after a      *)
(*   while, so that a crashed client cannot block everybody for ever.      *)
(*   Show that two clients never write at the same time.                   *)
(*                                                                         *)
(* It parses, TLC reports no error, and the assistant's summary says       *)
(* "mutual exclusion verified". Your homework is to find out why none of   *)
(* that means what it seems to mean. There are three separate flaws.       *)
(***************************************************************************)

CONSTANT Clients

None == "none"

VARIABLES
    holder,         \* lock service: who holds the lease, or None
    writing         \* the clients that believe they hold the lease
                    \* and are writing to storage

vars == <<holder, writing>>

TypeOK ==
    /\ holder \in Clients \cup {None}
    /\ writing \subseteq Clients

Init ==
    /\ holder = None
    /\ writing = {}

Acquire(c) ==
    /\ holder = None
    /\ holder' = c
    /\ writing' = writing \cup {c}

Release(c) ==
    /\ holder = c
    /\ holder' = None
    /\ writing' = writing \ {c}

\* The lease times out.
Expire ==
    /\ holder /= None
    /\ holder \notin writing
    /\ holder' = None
    /\ UNCHANGED writing

Next == Expire \/ \E c \in Clients : Acquire(c) \/ Release(c)

Spec == Init /\ [][Next]_vars

-----------------------------------------------------------------------------
MutualExclusion == \A c1, c2 \in writing : c1 = c2

NoWriteAfterExpiry == \A c \in Clients : (holder = "expired" /\ c \in writing) => FALSE

=============================================================================
