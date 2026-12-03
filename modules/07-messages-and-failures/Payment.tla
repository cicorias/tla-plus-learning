------------------------------ MODULE Payment -------------------------------
(***************************************************************************)
(* Module 07: a client asks a payment server to charge a card, over a      *)
(* network that can lose messages. The client cannot tell "my request was  *)
(* lost" from "the reply was lost", so on a timeout it sends again.        *)
(***************************************************************************)
EXTENDS Naturals

CONSTANTS
    MaxSends,       \* how many times the client is willing to send
    Dedup           \* TRUE: the server remembers request ids it has handled

VARIABLES
    sends,          \* client: number of times the request has been sent
    confirmed,      \* client: TRUE once it has seen a reply
    requests,       \* network: copies of the request in flight
    replies,        \* network: copies of the reply in flight
    charges,        \* server: number of times the card was charged
    seen            \* server: TRUE once this request id has been handled

vars == <<sends, confirmed, requests, replies, charges, seen>>

TypeOK ==
    /\ sends \in 0..MaxSends
    /\ confirmed \in BOOLEAN
    /\ requests \in 0..MaxSends
    /\ replies \in 0..MaxSends
    /\ charges \in 0..MaxSends
    /\ seen \in BOOLEAN

Init ==
    /\ sends = 0
    /\ confirmed = FALSE
    /\ requests = 0
    /\ replies = 0
    /\ charges = 0
    /\ seen = FALSE

\* The first send, or a retry after a timeout. A timeout is just "the client
\* got tired of waiting": it may fire whenever no reply has arrived yet.
ClientSend ==
    /\ ~confirmed
    /\ sends < MaxSends
    /\ sends' = sends + 1
    /\ requests' = requests + 1
    /\ UNCHANGED <<confirmed, replies, charges, seen>>

ServerHandle ==
    /\ requests > 0
    /\ requests' = requests - 1
    /\ IF Dedup /\ seen
         THEN UNCHANGED <<charges, seen>>           \* seen it: do not charge again
         ELSE charges' = charges + 1 /\ seen' = TRUE
    /\ replies' = replies + 1                       \* reply either way
    /\ UNCHANGED <<sends, confirmed>>

ClientReceive ==
    /\ replies > 0
    /\ replies' = replies - 1
    /\ confirmed' = TRUE
    /\ UNCHANGED <<sends, requests, charges, seen>>

LoseRequest ==
    /\ requests > 0
    /\ requests' = requests - 1
    /\ UNCHANGED <<sends, confirmed, replies, charges, seen>>

LoseReply ==
    /\ replies > 0
    /\ replies' = replies - 1
    /\ UNCHANGED <<sends, confirmed, requests, charges, seen>>

Next == ClientSend \/ ServerHandle \/ ClientReceive \/ LoseRequest \/ LoseReply

Spec == Init /\ [][Next]_vars

-----------------------------------------------------------------------------
\* The customer is never charged twice for one order.
AtMostOnce == charges <= 1

\* The client is only told "paid" when the charge really happened.
ConfirmedMeansCharged == confirmed => charges >= 1

\* Witness (expected to be violated): a confirmation is actually reachable.
NeverConfirmed == ~confirmed

=============================================================================
