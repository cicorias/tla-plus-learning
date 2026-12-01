---------------------------- MODULE MessageQueue ----------------------------
(***************************************************************************)
(* Module 04: sequences and records. A producer puts numbered messages on  *)
(* a bounded FIFO queue; a consumer takes them off.                        *)
(***************************************************************************)
EXTENDS Naturals, Sequences

CONSTANTS
    Capacity,       \* how many messages the queue can hold
    MaxMessages     \* how many messages the producer will ever send

VARIABLES
    queue,          \* sequence of records waiting to be consumed
    nextId,         \* id the producer will give its next message
    received        \* sequence of ids the consumer has taken, in order

vars == <<queue, nextId, received>>

Message == [id : 1..MaxMessages, kind : {"order", "refund"}]

TypeOK ==
    /\ queue \in Seq(Message)
    /\ nextId \in 1..(MaxMessages + 1)
    /\ received \in Seq(1..MaxMessages)

Init ==
    /\ queue = <<>>
    /\ nextId = 1
    /\ received = <<>>

Send(kind) ==
    /\ nextId <= MaxMessages
    /\ Len(queue) < Capacity
    /\ queue' = Append(queue, [id |-> nextId, kind |-> kind])
    /\ nextId' = nextId + 1
    /\ UNCHANGED received

Receive ==
    /\ queue /= <<>>
    /\ received' = Append(received, Head(queue).id)
    /\ queue' = Tail(queue)
    /\ UNCHANGED nextId

Next ==
    \/ \E kind \in {"order", "refund"} : Send(kind)
    \/ Receive

Spec == Init /\ [][Next]_vars

-----------------------------------------------------------------------------
Bounded == Len(queue) <= Capacity

\* The consumer sees 1, 2, 3, ... with no gaps and nothing out of order.
InOrder == \A i \in 1..Len(received) : received[i] = i

\* Every message sent so far is either still queued or already received.
NothingLost == Len(queue) + Len(received) = nextId - 1

=============================================================================
