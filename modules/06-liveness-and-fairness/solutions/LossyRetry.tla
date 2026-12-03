----------------------------- MODULE LossyRetry -----------------------------
(***************************************************************************)
(* Module 06 homework: a sender keeps re-sending one message over a        *)
(* network that may lose it. Does the message eventually arrive?           *)
(* Solution: which fairness assumptions make the answer yes?               *)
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

\* Attempt 1: weak fairness everywhere. Not enough - every loss disables
\* Deliver, so Deliver is never *continuously* enabled and WF promises nothing.
WeakSpec == Spec /\ WF_vars(Send) /\ WF_vars(Deliver)

\* Attempt 2: strong fairness on Deliver. The sender keeps re-sending, so
\* Deliver is enabled again and again, and SF then forces it to happen.
\* In words: "the network does not lose *every* copy of the message".
StrongSpec == Spec /\ WF_vars(Send) /\ SF_vars(Deliver)

-----------------------------------------------------------------------------
EventuallyDelivered == <>delivered

=============================================================================
