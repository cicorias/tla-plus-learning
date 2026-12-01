# Module 15 — LLM-assisted specification

> **Part III** · about 4 hours · prerequisite: [module 14](../14-trellis-dsl/README.md)

## Overview

So far the LLM has been the thing being fenced in. This module turns it
round: using an LLM to help *write* specifications. Language models are
good at this — they have read a great deal of TLA+ — and the combination
of a fast drafter with an incorruptible checker is powerful. It is also a
reliable way to produce a spec that passes TLC and proves nothing.

The skill this module teaches is **auditing**: taking a spec you did not
write, with a green tick next to it, and finding out what it actually
establishes. You will need that skill whether the author was a model, a
colleague, or you six months ago.

## You will learn

- What to delegate to an LLM and what you must keep
- The seven ways a spec ends up green for the wrong reason
- A review checklist built from module 10's habits
- A working loop: draft, check, audit, repeat
- Where formal tools fit in checking *other* LLM output

## Who does what

| Task | Who | Why |
|---|---|---|
| Decide what "correct" means (the properties) | **You** | It is a statement of intent. A model can suggest; only you can know. |
| Decide what may fail and what is assumed | **You** | Every assumption is a liability you will be holding. |
| Draft `Init`, actions, `TypeOK`, config | LLM | Tedious, pattern-heavy, easy to check. |
| Translate prose protocol descriptions into actions | LLM, then you | Fast first draft; verify against the source line by line. |
| Explain a counterexample | LLM | Good at narrating traces. Check the narration against the trace. |
| Suggest invariants and witnesses | LLM | A useful brainstorm; you choose. |
| Decide whether the spec satisfies the property | **TLC** | The only participant that cannot be talked round. |
| Decide whether the spec describes the real system | **You** | No tool can see your system. |

The checker answers exactly one question: *does this spec satisfy this
property under these assumptions?* An LLM that is asked to "make TLC pass"
has three things it can change — the spec, the property and the
assumptions — and only one of them is the design. Weakening the other two
is always easier.

## Seven ways to be green for the wrong reason

You have met every one of these already. Collected, they are the audit.

| # | Failure | Looks like | Module |
|---|---|---|---|
| 1 | **Model too small** | One client, one message, one term: the property is trivially true | 10 |
| 2 | **Vacuous invariant** | `A => B` where `A` is unreachable — often a misspelt string | 02, 10 |
| 3 | **Over-constrained actions** | A guard that quietly excludes the bad scenario; a failure action that is missing or politely waits | 03, 10 |
| 4 | **Wishful fairness** | Strong fairness on a choice; fairness on a fault | 06, 13 |
| 5 | **Property restates the mechanism** | The invariant is the guard, rephrased | 12 |
| 6 | **Atomicity too coarse** | Check-and-act, or read-and-write, in one action the real system cannot perform atomically | 05 |
| 7 | **The property was edited** | The invariant got an extra `=>`, or moved from "always" to "when idle", until it passed | — |

Number 7 has no module because it is not a modelling error; it is a process
error, and LLM-assisted workflows make it frictionless. A model asked to
fix a failing check will often "fix" the check. Treat every change to a
property or a fairness condition as a change to the *requirements*, to be
reviewed by a human, separately from changes to the design.

## A worked audit

Open [`LeaseLockDraft.tla`](LeaseLockDraft.tla). Its header says where it
came from: a prompt describing a lease-based lock, and a draft that
"verifies mutual exclusion".

```sh
cd modules/15-llm-assisted-specs
mise run tlc LeaseLockDraft.tla
```

```
Model checking completed. No error has been found.
3 states generated, 2 distinct states found
```

Stop there. **Two distinct states.** Habit 3 from module 10 — read the
numbers — has already told you something is wrong: a lock service for
several clients, with acquire, release and expiry, has two states?

The rest is this module's homework: find the three flaws, repair the
*model*, watch TLC find a genuine bug in the *design*, and then fix the
design. The punchline is that the design in the prompt — leases as a
mutual-exclusion mechanism — is unsound, famously so, and the draft spec
hid that behind a guard that makes time wait for the client.

## The review checklist

Use this on any spec you did not write this week.

**Size and shape**

- [ ] How many distinct states? Is that plausible? What is the depth?
- [ ] Are the constants in the config large enough for the property to be
      *violable* — at least two of everything that can conflict?

**Reachability**

- [ ] For every action: a witness that it fires.
- [ ] For every invariant `A => B`: a witness that `A` is reachable.
- [ ] For the scenario the spec exists to study: a witness that it occurs.

**Honesty of the model**

- [ ] List every guard. For each: is this a rule the *system* enforces, or
      a courtesy the *environment* is assumed to extend?
- [ ] Faults (loss, crash, expiry, timeout): are they unconditional? Can
      they happen at the worst moment?
- [ ] For each action: could the real system be interrupted in the middle?

**Properties**

- [ ] Is each property stated in terms of outcomes, not of the mechanism?
- [ ] Mutate the design to break each property. Does the check fail?
- [ ] Diff the properties against the original requirements. Has any been
      weakened?

**Assumptions**

- [ ] List every fairness condition. Is each about infrastructure, and
      defensible? (Module 13's rule.)
- [ ] Is any `CONSTRAINT`, `SYMMETRY` or definition override changing what
      is being checked?

## Working with a model: what helps

- **Give the properties first, in English, and tell it they are fixed.**
  "These three properties are the requirements. Do not change them. If TLC
  finds a violation, explain the trace and propose a change to the
  *protocol*."
- **Ask for the assumptions as a list.** "List everything this spec
  assumes about the network, about failures and about timing." Then read
  the list like a contract.
- **Ask for witnesses and mutants along with the spec.** "For each action
  give a config that shows it is reachable. For each invariant give a
  one-line mutation of the spec that should make it fail." A draft that
  arrives with its own tests is much easier to trust — and you run them,
  the model does not.
- **Let it run the checker, if it can.** An agent with access to TLC
  converges much faster than one guessing. Then audit *what it changed*
  to get to green, with the checklist above.
- **Have it narrate counterexamples**, and verify the narration against
  the raw trace. Explanations are where a model's fluency most outruns its
  accuracy.
- **Keep specs small.** One protocol, one page. Models and reviewers both
  degrade with length.

What does not help: "write a TLA+ spec for our system and verify it". You
will get a spec, and a verification.

## Formal tools as the judge of other LLM output

The same division of labour — fluent drafter, strict checker — applies
beyond specs, and is the most promising general recipe for making LLM
output trustworthy:

| LLM produces | Checked by |
|---|---|
| A TLA+ spec | TLC, plus your audit |
| Code | compiler, type checker, tests, property-based tests |
| Code with a formal contract | a verifier (Dafny, Verus, and similar) |
| A mathematical proof | a proof assistant (Lean, Coq / Rocq, Isabelle) |
| A structured tool call | a schema validator — and the harness rules of modules 11–14 |

In every row the checker is useful to exactly the extent that it cannot be
persuaded. And in every row the same gap remains: the checker confirms the
output meets the *stated* specification, and somebody has to make sure the
stated specification is the one that was wanted. That somebody is you, and
this course has been training you for it.

## Checkpoints

<details><summary>A model proposes fixing a failing liveness check by adding <code>SF_vars(Retry)</code>. What do you ask?</summary>

Is `Retry` a choice or a piece of infrastructure? What in the real system
guarantees it happens if repeatedly possible? If the answer is "the model
will probably retry", the fix is wishful (failure 4). If it is "a scheduler
with a retry queue", it may be fine — and should be written down.

</details>

<details><summary>Why is "2 distinct states" enough to distrust LeaseLockDraft before reading it?</summary>

A lock service with several clients and three kinds of event should have
at least one state per holder plus the free state, and more once clients
can outlive their leases. Two states means either the model has one client
or almost nothing is enabled. Either way the property has not been tested.

</details>

<details><summary>TLC is the judge of whether a spec satisfies a property. What is it not the judge of?</summary>

Whether the spec describes your system, whether the property is the one you
need, and whether the assumptions hold in production. Those three are
human judgements, and they are where LLM-drafted specs fail.

</details>

## Key takeaways

- You own the properties and the assumptions. Delegate the drafting.
- "Make TLC pass" can be satisfied by weakening the property or the
  assumptions. Review those changes as requirement changes.
- Audit with numbers, witnesses, mutations, and a list of every guard and
  every fairness condition.
- A fluent drafter plus a strict checker is the right architecture — for
  specs, for code, for proofs. The remaining gap is always "is this the
  right spec?".

**Next:** [homework](homework.md), [quiz](quiz.md), then the
[capstone](../16-capstone/README.md).
