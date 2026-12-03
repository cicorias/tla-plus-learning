# Module 07 — Messages and failures

> **Part II** · about 4 hours · prerequisite: Part I

## Overview

A distributed system is a set of processes that share nothing and talk by
sending messages — over a network that loses, delays, duplicates and
reorders them, between machines that crash. This module shows how to model
all of that in a few lines, and uses it to study the most common
distributed-systems bug there is: doing something twice.

Keep this module in mind when you reach Part III. An LLM agent calling a
tool over HTTP is a client, a server and an unreliable network; everything
here applies unchanged.

## You will learn

- Three ways to model a network, and what each one assumes
- How to model loss, duplication, reordering, crashes and timeouts
- Why a client cannot tell a lost request from a lost reply
- At-most-once, at-least-once and "exactly-once" delivery
- **Idempotency**: the standard cure for retries

## What changes when you distribute

In module 05 processes shared a variable and a step was instantaneous. Now:

1. **No shared state.** A process sees only its own variables and the
   messages that reach it.
2. **Messages take time, or never arrive.** Sending and receiving are
   separate steps, with arbitrary other steps in between.
3. **Partial failure.** One machine dies while the others carry on, and
   the survivors cannot tell "dead" from "slow".
4. **No global clock.** "At the same time" has no meaning between machines.

Each of these is modelled with tools you already have.

## Modelling the network

The network is just a variable holding the messages in flight. The choice of
data structure *is* the choice of network assumptions.

| Model | Variable | Loss | Duplication | Reordering | Typical use |
|---|---|---|---|---|---|
| **Set, never removed** | `msgs` — set of all messages ever sent | implicit (never received) | yes | yes | consensus protocols; the harshest and cheapest model |
| **Counter / bag** | number of copies in flight | explicit `Lose` action | yes, if sent twice | yes | when "how many copies" matters, as with retries |
| **Sequence per channel** | `chan[a][b]` — a queue | explicit | no | no | protocols that assume TCP-like channels |

The first one deserves a second look, because it is so economical:

```tla
Send(m)    == msgs' = msgs \cup {m}
Receive(m) == m \in msgs /\ ...        \* msgs is NOT changed
```

Because a received message stays in the set, it can be received again
(duplication) and any message can be picked at any time (reordering,
delay). A message that is never picked was, in effect, lost. Three failure
modes for the price of none. Modules 08 and 09 use it.

### Faults are just actions

| Real-world event | Model |
|---|---|
| Message lost | an action that removes it (or: it is simply never received) |
| Message duplicated | not removing it on receipt |
| Process crashes | an action that resets its *volatile* variables and keeps its *durable* ones |
| Timeout | an action with no guard about time: "the process gave up waiting" may happen whenever it is still waiting |

The last row is the important one. There is no clock in the model. A timeout
is modelled as a step that *can happen at any moment*, which covers every
possible timeout setting at once — including the awkward case where the
timeout fires just before the reply arrives.

Fault actions get **no fairness** (module 06): they may happen, never must.

## The double charge

[`Payment.tla`](Payment.tla): a client asks a server to charge a card. If no
reply comes, the client sends the request again.

```tla
ClientSend ==                       \* first send, or a retry after a timeout
    /\ ~confirmed
    /\ sends < MaxSends
    /\ sends' = sends + 1
    /\ requests' = requests + 1
    /\ UNCHANGED <<confirmed, replies, charges, seen>>

ServerHandle ==
    /\ requests > 0
    /\ requests' = requests - 1
    /\ IF Dedup /\ seen
         THEN UNCHANGED <<charges, seen>>
         ELSE charges' = charges + 1 /\ seen' = TRUE
    /\ replies' = replies + 1
    /\ UNCHANGED <<sends, confirmed>>
```

plus `ClientReceive`, `LoseRequest` and `LoseReply`. The network here is a
pair of counters: copies of the request and copies of the reply in flight.

The property:

```tla
AtMostOnce == charges <= 1
```

Run the naive server (`Dedup = FALSE`):

```sh
cd modules/07-messages-and-failures
mise run tlc Payment.naive.cfg
```

```
State 2: <ClientSend>     sends = 1, requests = 1
State 3: <ClientSend>     sends = 2, requests = 2      (impatient: timed out, sent again)
State 4: <ClientSend>     sends = 3, requests = 3
State 5: <ServerHandle>   charges = 1
State 6: <ServerHandle>   charges = 2                  AtMostOnce violated
```

TLC's shortest counterexample does not even need a lost message: the timeout
fired early and both copies arrived. In production the usual story is the
longer one — request arrives, card is charged, *reply* is lost, client
retries — and it is the same bug.

### The client cannot know

From the client's side, these two situations look identical: silence.

```
request lost:     client --X        server        (nothing happened)
reply lost:       client ----------> server
                  client        X--- server        (the charge DID happen)
```

So the client has exactly two choices on a timeout, and each has a name.

| Choice | Name | Guarantee | Risk |
|---|---|---|---|
| Do not retry | **at-most-once** | never charged twice | may never be charged; client left not knowing |
| Retry | **at-least-once** | eventually charged (if the network co-operates) | may be charged twice |

`Payment.noretry.cfg` (`MaxSends = 1`) shows the first: `AtMostOnce` holds
trivially. There is no third choice at the network level. "Exactly-once
delivery" does not exist.

### Idempotency

What does exist is exactly-once *effect*: deliver at least once, and make
the receiver immune to duplicates. An operation is **idempotent** if doing
it twice has the same effect as doing it once.

"Charge £10" is not idempotent. "Charge £10 for request #4711, unless
request #4711 has been handled already" is. The client attaches the same
**idempotency key** to every retry; the server remembers the keys it has
processed. In the spec that memory is the variable `seen`:

```sh
mise run tlc Payment.cfg        # Dedup = TRUE: retries are safe
```

`AtMostOnce` now holds with retries on. Notice the server still *replies* to
a duplicate; the client still needs its answer.

The fourth config is a habit to acquire now:

```sh
mise run tlc Payment.witness.cfg
```

It checks the false invariant `NeverConfirmed` and expects a violation — a
**witness** that the happy path is reachable at all. A model in which the
client can never be confirmed would satisfy `AtMostOnce` too.

## Crashes: volatile and durable state

A crash is an action that wipes what was in memory and keeps what was on
disk. The modelling work is deciding which variable is which:

```tla
Crash(s) ==
    /\ memory' = [memory EXCEPT ![s] = InitialMemory]     \* volatile: lost
    /\ UNCHANGED disk                                     \* durable: kept
```

You will see this in module 09 (a server that forgets its vote) and in
module 13 (an agent orchestrator that forgets it already issued a refund).
In `Payment.tla`, ask yourself: is `seen` volatile or durable? What happens
to `AtMostOnce` if the server can crash and `seen` is in memory? That is
homework question 1.

## Checkpoints

<details><summary>In the "set, never removed" model, how is message loss represented?</summary>

It is not represented by any action. A lost message is one that is in the
set but that no process ever happens to receive. Since nothing forces a
receive, every behaviour with a lost message is already included.

</details>

<details><summary>Why is a timeout modelled without any notion of time?</summary>

Because the spec should be correct for every timeout value and every network
delay. "May happen at any moment while waiting" includes all of them,
especially the dangerous one where the timeout and the reply cross.

</details>

<details><summary>Is "set x to 5" idempotent? Is "add 5 to x"?</summary>

The first is: doing it twice leaves x at 5. The second is not. Designing
operations as "set to" rather than "add to" is the cheapest form of
idempotency — though it has its own problem when messages are reordered,
which is this module's homework.

</details>

## Key takeaways

- The network is a variable; its data structure encodes your assumptions.
- Faults are ordinary actions without fairness. Timeouts are steps that may
  happen at any time.
- Silence is ambiguous: lost request and lost reply look the same.
- Retry ⇒ duplicates. Make the receiver idempotent with a key it remembers.
- Always check a witness: a spec where nothing happens is safe.

**Next:** [homework](homework.md), [quiz](quiz.md), then
[module 08](../08-two-phase-commit/README.md).
