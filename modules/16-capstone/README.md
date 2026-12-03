# Module 16 — Capstone

> **Part III** · 10–15 hours · prerequisite: everything

## Overview

Specify and verify an LLM agent system of your own, end to end: decide
what it must guarantee, model it, find the bugs, fix the design, and write
down honestly what you have and have not shown. This is the work you would
do before building such a system for real, and the write-up is the kind of
document that belongs in a design review.

## The brief

Choose one system. Either take one of these or bring your own (your module
11 homework 4 is a ready-made start).

**A. Inbox assistant.** Reads the user's email, searches the web, drafts
and sends replies, deletes mail, adds calendar events. The catch: an inbox
is private *and* attacker-writable.

**B. Coding agent.** Reads a private repository, fetches documentation
from the web, runs tests, runs shell commands, opens pull requests.
Optionally two agents working in the same repository.

**C. Support desk with handoffs.** A triage agent routes customer tickets
to billing and technical agents. Billing can issue refunds through a
payment API that sometimes times out. The orchestrator can crash and
resume.

**D. Your own system.** It must have at least: one tool with an
irreversible effect, one source of untrusted content, and one of {private
data and an outbound channel, a crash-and-resume path, a second agent}.

## Deliverables

1. **Requirements** (half a page). Three to six properties in plain
   English, each marked *never* / *at most* / *always eventually*, and
   each with the component that must enforce it.
2. **A Trellis baseline.** The tools, limits, rules and assertions that
   Trellis can express, all passing — plus, for each assertion, a
   one-change variant that fails, with the counterexample.
3. **A hand-written TLA+ spec** covering at least **one** thing Trellis
   cannot express. Start from `mise run trellis compile`, or from a blank
   file. Pick from:
   - tool arguments and approval of the exact call (module 12);
   - single-use or expiring approvals (module 12);
   - a sub-agent and taint propagation across the boundary (module 12);
   - orchestrator crash and resume with idempotency keys (module 13);
   - two agents and a shared artefact, or handoffs (module 13);
   - a refinement: your detailed spec implements a simpler one (module 08).
4. **An audit** of your own spec, using module 15's checklist: state
   counts, a witness per action and per invariant antecedent, a mutation
   per property, a list of every guard on a fault, every fairness
   condition and why it is defensible.
5. **A one-page write-up**: what is proven; under which assumptions; what
   is explicitly *not* proven; and what the real harness must do for the
   model to be faithful (the proof obligations).

## Suggested milestones

| Step | Time | Output |
|---|---|---|
| 1. Requirements in English | 1 h | deliverable 1 |
| 2. Dictionary: actors, messages, state, failures (module 11) | 1 h | a table |
| 3. Trellis baseline, passing | 1–2 h | deliverable 2, first half |
| 4. Break each assertion; keep the traces | 1 h | deliverable 2, second half |
| 5. Hand-written spec: `TypeOK`, actions, witnesses — no properties yet | 2–3 h | every action reachable |
| 6. Properties; first counterexamples; fix the *design* | 2–3 h | deliverable 3 |
| 7. Add one failure (crash, timeout, expiry) and re-check | 1–2 h | |
| 8. Liveness, with fairness you can defend | 1 h | |
| 9. Audit | 1–2 h | deliverable 4 |
| 10. Write-up | 1 h | deliverable 5 |

Put every `.cfg` under the `EXPECT` convention so that
`mise run check 16` verifies your whole project.

## Rubric

Score each line 0 (absent), 1 (attempted) or 2 (solid). 16 or more out of
20 is a strong capstone.

| # | Criterion |
|---|---|
| 1 | Properties are stated as outcomes, in terms of ground truth, not of the mechanism |
| 2 | There is at least one safety and one liveness property |
| 3 | The model is treated as unconstrained; every assumption about it is listed |
| 4 | Faults can occur at the worst moment (no polite timeouts, crashes or expiries) |
| 5 | Atomicity is justified: no action does more than the real system can do in one step |
| 6 | Every action and every invariant antecedent has a witness |
| 7 | Every property has a mutation that makes it fail |
| 8 | Fairness is assumed only of infrastructure, and each condition is defended |
| 9 | At least one real design flaw was found by TLC and fixed in the design (not in the property) |
| 10 | The write-up states plainly what is not proven, and lists the proof obligations on the implementation |

Criterion 9 deserves a comment. If TLC never surprised you, the model was
probably too small or too kind. Go looking: add a crash, a second client, a
retry.

## Reference material

[`reference/`](reference/README.md) contains a baseline for brief A and a
discussion of what a full solution adds. Look at it after your own step 4,
not before.

## After the capstone

Take the [final exam](../../exams/final-exam.md) (`mise run quiz final`).
Then apply this to something real and small at work: one protocol, one
page, one afternoon. That is how the habit forms.
