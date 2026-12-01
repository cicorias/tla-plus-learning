# Module 13 — Reliable and multi-agent workflows

> **Part III** · about 5 hours · prerequisite: [module 12](../12-guardrails/README.md)

## Overview

Agents now run for hours, survive restarts, call tools that move money, and
hand work to other agents. Each of those is a distributed-systems problem
you have already solved once in Part II. This module revisits three of them
in agent form: doing a side effect exactly once across crashes, getting a
task finished when agents can pass it around, and several agents editing
the same thing.

It also contains the course's sharpest lesson about fairness: how easy it
is to make a broken design pass by assuming the model will behave.

## You will learn

- How **durable execution** (checkpoint and resume) duplicates side effects,
  and how idempotency keys fix it
- Where an idempotency key must come from
- **Livelock**: a system that is busy for ever and achieves nothing
- Why fairness assumptions about an LLM's *choices* are indefensible
- Lost updates between agents, and optimistic concurrency

## Part 1 — Exactly once, across a crash

An agent workflow reaches the step "issue the refund". The orchestrator
calls the tool, then records the step as done in a durable log. If the
process dies, it restarts and resumes from the log.

[`DurableAgent.tla`](DurableAgent.tla) separates three kinds of state — the
same distinction as module 07, and the whole content of the problem:

```tla
VARIABLES
    phase,      \* orchestrator MEMORY: lost in a crash
    logged,     \* durable LOG: survives
    refunds,    \* the OUTSIDE WORLD: survives, and cannot be undone
    keySeen,    \* the TOOL's memory of the idempotency key
    crashes
```

```tla
CallTool ==
    /\ phase = "start"
    /\ ~logged
    /\ refunds' = IF UseIdempotencyKey /\ keySeen THEN refunds ELSE refunds + 1
    /\ keySeen' = TRUE
    /\ phase' = "called"
    /\ UNCHANGED <<logged, crashes>>

Checkpoint ==
    /\ phase = "called"
    /\ logged' = TRUE
    /\ phase' = "finished"
    /\ UNCHANGED <<refunds, keySeen, crashes>>

Crash ==
    /\ crashes < MaxCrashes
    /\ crashes' = crashes + 1
    /\ phase' = "start"
    /\ UNCHANGED <<logged, refunds, keySeen>>
```

```sh
cd modules/13-reliable-and-multi-agent
mise run tlc DurableAgent.nokey.cfg
```

```
State 2: <CallTool>   refunds = 1, phase = "called", logged = FALSE
State 3: <Crash>      phase = "start"
State 4: <CallTool>   refunds = 2
```

The crash landed in the gap between doing and recording. On restart the log
says "not done", and the orchestrator does it again. There is always a gap:
the tool call and the log write are two different systems and cannot be
made into one atomic step.

### Could we log first?

Reverse the order — record "done", then call — and a crash in the gap
leaves a step that is logged and never executed: the customer is told about
a refund that never happens. Two orders, two failure modes; they are
at-least-once and at-most-once from module 07. Reordering never yields
exactly-once.

### Idempotency keys

As in module 07: accept that the call may happen twice, and make the second
one harmless. The orchestrator sends a key with the call; the tool
remembers keys and ignores repeats.

```sh
mise run tlc DurableAgent.cfg     # UseIdempotencyKey = TRUE
```

Both invariants and the liveness property hold:

```tla
AtMostOneRefund       == refunds <= 1
FinishedMeansRefunded == phase = "finished" => refunds = 1
EventuallyFinished    == <>[](phase = "finished")
```

Three practical conditions hide inside the single boolean `keySeen`:

1. **The key must be the same on every attempt.** It has to be derived
   from durable facts — workflow id plus step number — and never generated
   freshly (a random id, a timestamp) inside the step. A fresh key on each
   retry is no key at all.
2. **The key must not come from the model.** If the model re-plans after a
   restart and emits a "new" tool call for the same intent, a key derived
   from the call's text will differ. Tie the key to the workflow step, or
   persist the model's decision *before* acting on it.
3. **The tool must remember keys durably**, for at least as long as a
   retry can arrive (module 07, homework 1).

For tools you do not control and that offer no idempotency key, the
fallback is to *query before retrying* ("has refund X been issued?") —
which narrows the window but, as a check-then-act, does not close it — or
to require human confirmation on recovery.

## Part 2 — Handoffs and livelock

A common multi-agent pattern: a triage agent receives a task and may do it
or hand it to a specialist, who may do it or hand it on. Each decision is
an LLM's.

[`Handoff.tla`](Handoff.tla):

```tla
Complete(a) ==
    /\ ~done
    /\ owner = a
    /\ done' = TRUE
    /\ UNCHANGED <<owner, handoffs>>

HandOff(a, b) ==
    /\ ~done
    /\ owner = a
    /\ a /= b
    /\ LimitHandoffs => handoffs < MaxHandoffs
    /\ owner' = b
    /\ handoffs' = IF LimitHandoffs THEN handoffs + 1 ELSE handoffs
    /\ UNCHANGED done

EventuallyDone == <>done
```

```sh
mise run tlc Handoff.nolimit.cfg
```

```
State 1: owner = "triage"
State 2: <HandOff>  owner = "billing"
Back to state 1: <HandOff>
```

Triage hands to billing; billing hands back; for ever. This is a
**livelock**: unlike a deadlock, every component is active and every step
is legal. Nothing is stuck and nothing gets done. Logs show a healthy,
busy system. It is a pure liveness failure, invisible to every invariant.

### The fix, and why it works

```sh
mise run tlc Handoff.cfg          # LimitHandoffs = TRUE
```

With a handoff budget the property holds, under nothing stronger than
`WF_vars(Next)` ("the system keeps moving"). The reasoning is worth
following, because it is how liveness is engineered in general: once the
budget is spent, `HandOff` is disabled, so the *only* enabled step is
`Complete(owner)` — and weak fairness then forces it. The harness has
arranged matters so that the model eventually has no other move.

In a real system "the only move left is to do the work" would be a forced
final answer, an escalation to a human, or a failure report — some terminal
outcome the harness can impose without the model's co-operation.

### The tempting wrong fix

There is another way to make `EventuallyDone` pass without changing the
design at all:

```tla
WishfulSpec == Init /\ [][Next]_vars /\ \A a \in Agents : SF_vars(Complete(a))
```

```sh
mise run tlc Handoff.wishful.cfg      # passes. No handoff limit.
```

Strong fairness on `Complete(a)` says: *an agent that is offered the task
again and again will eventually choose to do it.* `Complete(triage)` is
enabled every time the task comes back to triage, so strong fairness
obliges it to happen. Green.

And worthless. Module 06 said a fairness condition is an assumption about
the environment that you must be able to defend. Scheduler fairness is
defensible: schedulers are built to be fair. This one says a language model
will not make the same choice for ever — when "keeps making the same
choice" is precisely the failure being investigated. The assumption *is*
the bug, restated as an axiom.

> **Rule for Part III.** Fairness may be assumed of infrastructure: the
> scheduler runs, the API returns or times out, the human queue is
> eventually served. Fairness may never be assumed of a model's
> *decisions*. If liveness needs the model to choose well, it is not a
> property of your system.

This is the liveness counterpart of module 11's "assume nothing about the
model", and it is the single easiest way to fool yourself — or to be
fooled by a spec someone else wrote (module 15).

## Part 3 — Several agents, one artefact

Two coding agents edit the same file. Each reads it, thinks, and writes
back its version. [`SharedWorkspace.tla`](SharedWorkspace.tla) is the
homework starter; you will recognise it immediately:

```tla
Read(a) ==
    /\ pc[a] = "read"
    /\ snapshot' = [snapshot EXCEPT ![a] = file]
    ...

Write(a) ==
    /\ pc[a] = "write"
    /\ file' = snapshot[a] \cup {a}       \* my copy, plus my edit
    ...
```

It is `LostUpdate` from module 05, with "thinking" — seconds or minutes of
model inference — between the read and the write. The window in which
another agent can write is not microseconds; it is the whole inference.
Lost updates between agents are not rare races. They are the default.

The standard remedies are the ones you know:

| Remedy | Idea | Cost |
|---|---|---|
| **Lock / lease** | one agent at a time holds the file | a crashed or slow agent blocks everyone; leases can expire under the holder (module 15) |
| **Optimistic concurrency** | write only if the file is still the version you read; otherwise re-read and retry | wasted work under contention; needs a retry bound |
| **Partition the work** | each agent owns disjoint files | needs a planner; integration happens later |
| **Merge** | writes are combined, not overwritten | only when edits commute (module 07's CRDT remark) |

The homework has you implement and verify the second.

## Checkpoints

<details><summary>Why can "call the tool" and "write the log" not be made atomic?</summary>

They change two different systems (the outside world and the orchestrator's
store) with no transaction spanning both. A crash can always fall between
them. The design must tolerate the gap, not wish it away.

</details>

<details><summary>What is the difference between deadlock and livelock, as TLC reports them?</summary>

Deadlock: a reachable state with no enabled action; TLC reports it without
any property. Livelock: an infinite behaviour of legal steps in which a
liveness property never comes true; TLC reports "Temporal properties were
violated" with a looping trace — and only if you stated the liveness
property.

</details>

<details><summary>Is WF_vars(Next) an assumption about the model?</summary>

Only in the weakest sense: that asking the model for a decision yields
*some* decision (or a timeout the harness handles). It says nothing about
*which*. That is why it is defensible — it is really an assumption about
the API and the harness's timeout.

</details>

## Key takeaways

- Durable execution re-runs steps. Side effects need idempotency keys
  derived from durable workflow state, not from the model and not from a
  clock.
- Livelock is busy failure; only a liveness property reveals it.
- Engineer liveness by making progress the only remaining move, with a
  budget enforced by the harness.
- Never assume fairness of a model's choices. A spec that needs it is
  describing a hope.
- Agents sharing an artefact have the lost-update problem with a
  minutes-wide race window.

**Next:** [homework](homework.md), [quiz](quiz.md), then
[module 14](../14-trellis-dsl/README.md).
