----------------------------- MODULE LossyRetry -----------------------------
(***************************************************************************)
(* Module 06 homework: a sender keeps re-sending one message over a        *)
(* network that may lose it. Does the message eventually arrive?           *)
(* Your job: add fairness (see homework.md).                               *)
(***************************************************************************)

VARIABLES
    inFlight,       \* TRUE while a copy of the message is on the wire
    delivered       \* TRUE once the receiver has the message

vars == <<inFlight, delivered>>

Init ==
    /\ inFlight = FALSE
    /\ delivered = FALSE

Send ==                             \* send, or re-send after a loss
    /\ ~delivered
    /\ ~inFlight
    /\ inFlight' = TRUE
    /\ UNCHANGED delivered

Lose ==                             \* the network drops the message
    /\ inFlight
    /\ inFlight' = FALSE
    /\ UNCHANGED delivered

Deliver ==
    /\ inFlight
    /\ inFlight' = FALSE
    /\ delivered' = TRUE

Next == Send \/ Lose \/ Deliver

Spec == Init /\ [][Next]_vars

-----------------------------------------------------------------------------
EventuallyDelivered == <>delivered

=============================================================================
