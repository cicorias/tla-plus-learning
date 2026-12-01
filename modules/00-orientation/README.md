# Module 00 — Orientation

> **Part 0** · about 1 hour · no prerequisites

## Overview

Before any syntax: what problem does TLA+ solve, who uses it, and what will
you be able to do at the end of this course that you cannot do now?

## You will learn

- What a *specification* is and how it differs from code and from tests
- What a *model checker* does
- What TLA+ is good at, and what it is the wrong tool for
- How to run the tools used in this course

## The problem: bugs that tests do not find

Imagine two cash machines connected to the same bank account holding £100.
Two people each withdraw £100 at the same instant. Each machine checks the
balance (£100 — fine), each hands over £100, each writes the new balance (£0).
The bank has lost £100.

Nothing in either machine's code is wrong on its own. The bug lives in the
*interleaving*: the order in which steps from different machines happen. You
would have to be very lucky to hit that ordering in a test, and very unlucky
not to hit it in production with a million customers.

Systems with several things happening at once — threads, servers, retries,
people, and (later in this course) LLM agents calling tools — have an
astronomical number of possible orderings. Tests sample a few. A **model
checker** tries *all* of them.

## Three words to get straight

**Specification (spec).** A precise description of what a system may do.
Not the code: the *design*. A spec for the cash machines would say "a machine
may read the balance; a machine may write a balance; ..." in a few dozen
lines.

**Property.** A precise statement of what you want to be true. "The bank's
books always balance." "Every request eventually gets an answer."

**Model checker.** A program that takes a spec and a property, explores every
state the spec can reach, and either says "the property holds in all of them"
or shows you a step-by-step example where it breaks (a *counterexample*, or
*error trace*).

That is the whole workflow of this course:

```
   write a spec  ->  state a property  ->  run the model checker
        ^                                          |
        |          fix the design   <-   read the counterexample
        +------------------------------------------+
```

## What TLA+ is

**TLA+** is a language for writing specifications, created by Leslie Lamport
(who also gave us Paxos, logical clocks and LaTeX). The name stands for
*Temporal Logic of Actions*; you will meet both halves of that name properly
in modules 03 and 06.

Things worth knowing up front:

- **TLA+ is mathematics, not a programming language.** A spec is a formula.
  There are no loops and no assignments; there are sets, functions and logic.
  This feels strange for about three modules and then becomes a relief:
  maths is far more compact than code.
- **You do not run a spec, you check it.** The checker used here is **TLC**,
  which ships with the TLA+ tools.
- **PlusCal** is a second language that looks like pseudocode and is
  translated into TLA+ automatically. You will learn both (module 05).
- **It is used in anger.** Amazon Web Services has written publicly about
  using TLA+ on S3, DynamoDB and other services, and about finding serious
  design bugs that had survived reviews and testing. Microsoft (Azure Cosmos
  DB), MongoDB and Elastic have published TLA+ specs of their own systems.

## What TLA+ is not

- **It does not verify your code.** It verifies your *design*. Keeping the
  code faithful to the design is a separate job (module 10 touches on it).
- **It does not prove things about infinitely large systems by itself.** TLC
  checks *finite* instances: 3 servers, 2 values, 4 messages. In practice,
  design bugs show up in small instances remarkably reliably — the "small
  scope hypothesis" — but it is a hypothesis, not a theorem.
- **It is not for everything.** If your system is a single thread turning
  inputs into outputs, write tests. Reach for TLA+ when there is concurrency,
  distribution, failure and recovery, or a protocol between parties who do
  not trust each other's timing.

## Where the course is going

| Part | Question it answers |
|---|---|
| I — Foundations | How do I describe *any* system as states and steps, and check it? |
| II — Distributed systems | What goes wrong when messages get lost and machines crash, and how do the classic protocols cope? |
| III — LLM systems | An LLM agent is a distributed system with one very unpredictable participant. What can we still guarantee? |

A word on Part III, because the phrase "formal verification for LLMs" gets
used for several different things. This course does not attempt to prove
anything about what goes on inside a neural network. It treats the model as a
box that may output *anything at all*, and verifies the machinery around it:
the loop that calls it, the rules that decide which tool calls are allowed,
the human approvals, the retries. If the guarantees hold when the model is
assumed to be as badly behaved as possible, they hold for the real one.

## Run it

Install the tools (see the [main README](../../README.md#setup-5-minutes)),
then:

```sh
mise run doctor
```

You should see four `ok` lines. The last one says TLC checked a spec called
`TrafficLight` — the subject of module 01.

Now try the course's own test suite on a single module:

```sh
mise run check 01
```

One line says `invariant Safe`. That is a spec which is *meant* to be broken:
it is your first homework.

## Checkpoint

<details><summary>Why can a model checker find bugs that tests miss?</summary>

Tests run a handful of executions, with whatever ordering of events the
machine happens to produce. A model checker explores every ordering the spec
allows, including the unlikely ones.

</details>

<details><summary>TLC reports "no error" for a spec with 3 servers. What have you learned about 5 servers?</summary>

Strictly, nothing: TLC checked the 3-server instance only. In practice design
bugs nearly always appear in small instances, so you have gained real
confidence — but not a proof.

</details>

## Key takeaways

- A spec describes a design; a property says what must be true; a model
  checker tries every possibility and shows a counterexample if there is one.
- TLA+ is maths for describing systems. TLC is the tool that checks it.
- It pays off where there is concurrency, distribution or failure.

**Next:** [homework](homework.md), [quiz](quiz.md), then [module 01](../01-states-and-behaviors/README.md).
