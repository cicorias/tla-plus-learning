# Module 14 — Trellis: a DSL over TLA+

> **Part III** · about 4 hours · prerequisite: [module 13](../13-reliable-and-multi-agent/README.md)

## Overview

By now you can specify an agent harness in TLA+. Most of your colleagues
cannot, and should not have to in order to ask "can this agent leak the
inbox?". This module is about raising the level of the language: first a
survey of higher-level languages that already exist, then **Trellis**, a
small domain-specific language built for this course that turns a
ten-line description of an agent's guardrails into TLA+ and a
model-checked verdict.

The point is not that you should use Trellis. The point is to see what a
DSL over TLA+ buys, what it costs, and how little code one takes — so that
you can judge the next one you meet, or build your own.

## You will learn

- What higher-level specification languages exist, and when to choose one
- What a domain-specific language (DSL) gains and gives up
- How Trellis works: its fixed model, its statements, its generated TLA+
- How to read counterexamples at the level of the domain
- How to extend the compiler — and when to drop down to TLA+

## Do you need something other than TLA+?

TLA+ is small, stable and unreasonably expressive. Its obstacles are
social and ergonomic: the notation is mathematical, there are no types, and
error messages assume you know the theory. Several languages address that.
Brief, deliberately conservative descriptions follow — check each
project's own documentation before relying on a detail.

| Language | What it is | Reach for it when |
|---|---|---|
| **PlusCal** | Pseudocode that translates to TLA+ (module 05). Ships with the TLA+ tools. | The algorithm is naturally sequential code per process. |
| **Quint** | A specification language with the same underlying logic as TLA+, a programming-language-style syntax, static types, a REPL and a simulator. From Informal Systems. | Your team would bounce off TLA+ notation but wants the same semantics. |
| **P** | A language of communicating state machines exchanging events, with a systematic-testing checker. Originated at Microsoft; used heavily at AWS. | Your system is naturally "machines sending events", and you want something close to code. |
| **FizzBee** | A Python-flavoured specification language with its own model checker. | You want the lowest possible syntax barrier for engineers who know Python. |
| **Alloy** | A relational modelling language with automatic bounded analysis; strong on data models and structural constraints, with temporal operators in Alloy 6. | The hard part is the *shape* of the data (permissions, schemas, graphs) more than the protocol. |
| **A DSL of your own** | A narrow language for one family of systems, compiled to one of the above. | You will check many systems of the same kind, and the people describing them are not specification experts. |

Related, but not languages: **Apalache** is an alternative, symbolic model
checker for TLA+ (and the engine behind Quint's verifier); **TLAPS** is the
TLA+ proof system.

None of these replaces what Parts I and II taught. The concepts — state,
action, invariant, fairness, refinement — are the same in all of them. The
syntax is what changes.

## Why a domain-specific language at all?

A general specification language makes you rebuild the domain every time:
the agent loop, the context flags, the timeout semantics, the history
variable. Module 12's and 13's specs each re-derived part of it.

A **DSL** fixes the domain model once and lets you state only what varies:

| | General language (TLA+) | DSL (Trellis) |
|---|---|---|
| You write | the whole system | which tools, which rules, which claims |
| Lines for a typical agent | 100–150 | 10–20 |
| Who can read it | people who know TLA+ | anyone on the team |
| Counterexamples | states and variables | "model proposes X, harness allows it" |
| What you can express | anything | what the fixed model anticipates |
| Hidden assumptions | the ones you wrote | the ones the DSL's author wrote |

The last two rows are the price. A DSL is a bet that most questions in the
domain have the same shape. When your question does not fit, you must be
able to get out — which is why Trellis emits readable TLA+ rather than
talking to the checker directly.

## Trellis in ten minutes

Read the full reference in [`trellis/README.md`](../../trellis/README.md).
The essentials:

```
agent RefundBot

tool lookup_order   private                    # labels describe what a tool touches
tool read_email     untrusted
tool send_email     external
tool issue_refund   destructive idempotent

limit steps 5                                  # budgets (module 11)
limit retries 1                                # timeouts and retries (module 13)
limit calls issue_refund 1

rule approve @destructive                      # human approval (module 12)
rule deny    @external when tainted and private    # taint policy (module 12)

assert never    @external when tainted and private
assert approved @destructive
assert at-most 1 issue_refund
assert terminates
```

Four kinds of statement:

- **`tool`** declares a tool and labels it. `private`, `untrusted` and
  `idempotent` mean something to the model; any other label is a name for
  a group.
- **`limit`** sets budgets the harness enforces.
- **`rule`** is harness policy: `deny` or `approve`, for a selector (a
  tool, an `@label`, or `any`), optionally `when` the context is `tainted`
  and/or `private`.
- **`assert`** is a claim to verify.

Rules are what the harness *does*. Assertions are what you *want to be
true*. Keeping the two apart — and letting the checker tell you whether the
first implies the second — is the whole idea of this course, in miniature.
A rule and the assertion it is meant to guarantee often look alike; they
are not redundant. Weaken the rule and the assertion fails.

### Run it

```sh
mise run trellis check trellis/examples/refund_bot.trellis
mise run trellis check trellis/examples/refund_bot_unsafe.trellis
```

The second file makes four "small" changes and gets four counterexamples.
Here is the one for a refund tool that is not idempotent:

```
FAIL  3. assert at-most 1 issue_refund   (line 23)
      counterexample:
     1. model proposes issue_refund
     2. harness allows issue_refund without asking anyone
     3. issue_refund times out (did its work but the reply was lost); harness retries
     4. issue_refund does its work AGAIN and returns
```

That is module 07's double charge and module 13's duplicated refund,
reported in four lines that a product manager can read.

## Under the bonnet

```sh
mise run trellis compile trellis/examples/refund_bot.trellis
```

writes `RefundBot.tla` and `RefundBot.cfg` to
[`trellis/examples/generated/`](../../trellis/examples/generated/). Open
the `.tla` file. You can read all of it.

**The fixed part** is the agent loop you know from module 11, with module
12's gate and module 13's timeouts:
`Propose`, `Block`, `Allow`, `AskHuman`, `HumanApproves`, `HumanDenies`,
`ToolSucceeds`, `ToolTimesOut`, `Finish`, `OutOfSteps`.

**The generated part** is small:

```tla
Denied(t) ==
    \/ t \in ExternalTools /\ tainted /\ private     \* line 17: rule deny @external when ...

NeedsApproval(t) ==
    \/ t \in DestructiveTools                        \* line 16: rule approve @destructive

\* line 19: assert never @external when tainted and private
Assert1 == \A e \in log : ~(e.tool \in ExternalTools /\ e.tainted /\ e.private)

\* line 20: assert approved @destructive
Assert2 == \A e \in log : e.tool \in DestructiveTools => e.approved
```

Three design decisions in the compiler are worth noticing, because each
applies a lesson from earlier in the course.

1. **Assertions talk about a history variable, not the mechanism.** `log`
   records real-world effects with the context at that moment. An
   assertion never mentions `Denied` or `NeedsApproval` — module 12's
   principle that properties must be stated against ground truth.
2. **Each assertion is checked separately.** TLC stops at the first
   violation, so the checker runs once per assertion and you get a trace
   for each.
3. **The model keeps only what the assertions ask about.** The first
   version of this compiler logged *every* effect. It was correct and, for
   an agent with six tools and no step limit, it did not finish: the number
   of possible logs is 2^(tools × contexts). The fix is module 10's
   abstraction advice, automated — log only the effects some assertion
   forbids (`Forbidden`), count effects only for tools an `at-most`
   assertion names (`Counted`), let those counters saturate just above the
   bound, and do not count steps when there is no step limit. The example
   went from 45,538 states to 1,077 with identical verdicts.

And the translation of traces back into the domain's words is about a
hundred lines of Python that parse TLC's output. Most of what makes a DSL
pleasant is this last step: failures explained in the user's vocabulary.

## What Trellis cannot say

Read the "What Trellis does not do" section of the reference; it is the
most important part. In brief: no tool arguments (so module 12's
`delete(tmp)` / `delete(prod)` bug is invisible), one agent and one
context, two context flags, an unconstrained human, and no connection to
your actual code.

Two consequences for how to use any DSL of this kind:

- **A pass means "the policy, as abstracted, has this property".** The
  abstraction is somebody else's. Know it before you trust it.
- **Use the escape hatch.** When the question does not fit, compile, and
  continue in TLA+ from the generated file. The capstone does exactly this.

## Checkpoints

<details><summary>refund_bot.trellis has both <code>rule approve @destructive</code> and <code>assert approved @destructive</code>. Is the assertion redundant?</summary>

No. The rule is what the harness does; the assertion is what must be true.
Change the rule to `rule approve @destructive when tainted` (as the unsafe
example does) and the assertion fails, with a trace. The assertion is the
requirement; the rule is one attempt at meeting it.

</details>

<details><summary>Why does Trellis count "effects" rather than "calls" for <code>at-most</code>?</summary>

Because a single call can take effect more than once: it times out after
doing its work and is retried. What the business cares about is how many
refunds happened in the world, not how many times the harness intended one.

</details>

<details><summary>With no <code>limit steps</code>, why does TLC still terminate?</summary>

The generated spec does not count steps in that case, and every other
counter is bounded or saturating. The *state space* is finite even though
*behaviours* can be infinite — which is exactly what lets TLC find the
infinite loop that violates `assert terminates`.

</details>

## Key takeaways

- Higher-level languages change the syntax and ergonomics, not the
  concepts.
- A DSL fixes a domain model and exposes only what varies: shorter,
  readable by more people, and limited to what its author anticipated.
- Keep policy (`rule`) and requirement (`assert`) separate, and let the
  checker connect them.
- Good counterexamples in domain vocabulary are most of a DSL's value.
- Always keep a route down to the underlying language.

**Next:** [homework](homework.md), [quiz](quiz.md), then
[module 15](../15-llm-assisted-specs/README.md).
