-------------------------- MODULE LeaseLockFencing --------------------------
(***************************************************************************)
(* Module 15 homework solution, step 2: fix the design, not the model.     *)
(* Leases cannot give mutual exclusion on their own, because a client can  *)
(* outlive its lease without knowing. The standard remedy is a fencing     *)
(* token: every lease carries a number that only goes up, every write      *)
(* carries its lease's number, and storage refuses a write whose number is *)
(* lower than one it has already seen.                                     *)
(***************************************************************************)
EXTENDS Naturals, Sequences

CONSTANTS
    Clients,
    MaxToken,       \* bound on leases granted, to keep the model finite
    Fencing         \* TRUE: storage checks tokens

None == "none"

VARIABLES
    holder,         \* lock service: who holds the lease, or None
    nextToken,      \* lock service: the token the next lease will carry
    token,          \* token[c]: the token of the lease c last acquired
    believes,       \* the clients that believe they hold the lease
    highest,        \* storage: the highest token it has accepted
    accepted        \* storage: tokens of accepted writes, in order

vars == <<holder, nextToken, token, believes, highest, accepted>>

TypeOK ==
    /\ holder \in Clients \cup {None}
    /\ nextToken \in 1..(MaxToken + 1)
    /\ token \in [Clients -> 0..MaxToken]
    /\ believes \subseteq Clients
    /\ highest \in 0..MaxToken
    /\ accepted \in Seq(1..MaxToken)

Init ==
    /\ holder = None
    /\ nextToken = 1
    /\ token = [c \in Clients |-> 0]
    /\ believes = {}
    /\ highest = 0
    /\ accepted = <<>>

Acquire(c) ==
    /\ holder = None
    /\ c \notin believes
    /\ nextToken <= MaxToken
    /\ holder' = c
    /\ token' = [token EXCEPT ![c] = nextToken]
    /\ nextToken' = nextToken + 1
    /\ believes' = believes \cup {c}
    /\ UNCHANGED <<highest, accepted>>

\* The lease times out. Nobody tells the client.
Expire ==
    /\ holder /= None
    /\ holder' = None
    /\ UNCHANGED <<nextToken, token, believes, highest, accepted>>

\* A client that believes it holds the lease writes, sending its token.
WriteAccepted(c) ==
    /\ c \in believes
    /\ ~Fencing \/ token[c] >= highest
    /\ highest' = IF token[c] > highest THEN token[c] ELSE highest
    /\ accepted' = Append(accepted, token[c])
    /\ UNCHANGED <<holder, nextToken, token, believes>>

\* Storage refuses a stale token; the client learns it has lost the lease.
WriteRejected(c) ==
    /\ c \in believes
    /\ Fencing
    /\ token[c] < highest
    /\ believes' = believes \ {c}
    /\ UNCHANGED <<holder, nextToken, token, highest, accepted>>

Release(c) ==
    /\ c \in believes
    /\ believes' = believes \ {c}
    /\ holder' = IF holder = c THEN None ELSE holder
    /\ UNCHANGED <<nextToken, token, highest, accepted>>

Next ==
    \/ Expire
    \/ \E c \in Clients : Acquire(c) \/ WriteAccepted(c) \/ WriteRejected(c) \/ Release(c)

Spec == Init /\ [][Next]_vars

-----------------------------------------------------------------------------
\* What fencing guarantees: once storage has accepted a write from a newer
\* lease, no write from an older lease is ever accepted again.
NoStaleWrites ==
    \A i, j \in 1..Len(accepted) : i < j => accepted[i] <= accepted[j]

\* What fencing does NOT guarantee (expected to be violated): that only one
\* client at a time believes it holds the lease.
OneBeliever == \A c1, c2 \in believes : c1 = c2

\* Keeps the model finite: explore at most this many writes.
FewWrites == Len(accepted) <= 4

=============================================================================
