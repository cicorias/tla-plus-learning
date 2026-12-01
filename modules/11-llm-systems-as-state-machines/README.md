# Module 11 — LLM systems as state machines

> **Part III** · about 4 hours · prerequisite: Parts I and II

## Overview

An LLM-based agent is a loop: ask the model what to do, do it, feed back
the result, repeat. Around the loop sit tools, permissions, budgets, human
approvals, retries and other agents. That is a concurrent, distributed,
failure-prone system — precisely what Parts I and II taught you to verify —
with one new ingredient: a participant whose behaviour nobody can predict.

This module shows how to handle that ingredient, and verifies the basic
agent loop.

## You will learn

- What "formal verification" can and cannot mean for LLM systems
- The central modelling move: the model as an **unconstrained** component
- The split between **model** and **harness**, and why all guarantees live
  in the harness
- How to map agent concepts onto what you already know
- How to specify and check an agent loop: allowlists, budgets, termination

## Three things people mean by "verifying an LLM"

| Meaning | Question | Tools | In this course? |
|---|---|---|---|
| Verifying the **network** | "For every input within ε of this one, is the output class the same?" | abstract interpretation, SMT, specialised neural-network verifiers | No. A different field, and it does not currently scale to large language models. |
| Verifying the **output** | "Is this answer / this generated code correct?" | tests, type checkers, proof assistants applied to what the model wrote | Touched on in module 15. |
| Verifying the **system** | "Whatever the model says, can the agent delete production / leak the inbox / spend £10,000 / run for ever?" | model checking — TLA+ | **Yes. This is Part III.** |

The third is where formal methods have real purchase today. It is also
where the costly failures are: not "the model said something silly" but
"the system let the silly thing happen".

## The central move: assume nothing about the model

You cannot write a spec of what an LLM will output. So do not try. Model it
as a component that may output **anything its interface allows, at any
time**:

```tla
ModelRequestsTool(t) ==
    /\ phase = "thinking"
    /\ BudgetLeft
    /\ request' = t
    ...

Next == \/ \E t \in Tools : ModelRequestsTool(t)
        \/ ModelFinishes
        \/ ...
```

`\E t \in Tools` — any tool, in any order, for ever, or stop at any moment.
There is no intelligence in this model and no malice either: just every
possibility at once. TLC explores them all.

This is the same move as module 07's network ("may lose anything, any
time") and module 09's failures. It has three consequences worth stating
plainly.

1. **What you prove holds for every model.** Today's, next year's, a
   fine-tune, a jailbroken one, one following instructions injected by an
   attacker. The proof does not mention the prompt, so no prompt can break
   it.
2. **Guarantees can only come from the harness.** If a property holds when
   the model is arbitrary, then ordinary deterministic code is enforcing
   it. Verification tells you *which* properties your code actually
   enforces and which you were hoping the model would respect.
3. **You cannot prove the agent is useful.** "The agent completes the
   task" depends on the model being good, which we declined to assume.
   What you can prove is the envelope: it never does X; it always stops; it
   never spends more than Y.

A system prompt that says "never delete files" is not a guardrail in this
sense. It changes probabilities. A harness that does not expose a delete
tool is a guardrail.

### When "anything" is too pessimistic

Sometimes the fully arbitrary model makes a property unprovable that you
still care about. Then you add an **assumption**, state it explicitly, and
own it — exactly as with fairness in module 06. Module 12 does this: a
model that has *not* read attacker-controlled text is assumed not to
exfiltrate data. Every such assumption is a place where your guarantee
rests on the model's behaviour; keep the list short and written down.

## A dictionary

| Agent concept | What it is, in this course's terms | Module |
|---|---|---|
| The model | a process with unconstrained choices | 11 |
| The harness / orchestrator | a process whose code we control | 11 |
| A tool call | a request/response exchange over an unreliable network | 07 |
| Tool-call timeout and retry | at-least-once delivery; needs idempotency | 07, 13 |
| Context window | state; "what the model has seen" matters for taint | 12 |
| Tool allowlist, permission rule | a guard on an action | 03, 12 |
| Human approval | another process; a message exchange; check-then-act hazards | 05, 12 |
| Step / token / cost budget | a counter that makes the model finite *and* the loop terminate | 10, 11 |
| Checkpoint / durable execution | durable versus volatile state across a crash | 07, 13 |
| Sub-agents, handoffs | more processes; deadlock, livelock, lost updates | 05, 06, 13 |
| "The agent is done" | a liveness property, needing fairness you can defend | 06, 13 |

Nothing in the right-hand column is new. Part III is application.

## The agent loop

Open [`AgentLoop.tla`](AgentLoop.tla).

```
            ModelRequestsTool          HarnessRuns           ToolReturns
  thinking ------------------> checking ----------> running ------------+
     ^  |                         |                                     |
     |  | ModelFinishes           | HarnessRejects                      |
     |  v                         v                                     |
     | done                    (back to thinking)                       |
     +------------------------------------------------------------------+
     |
     | HarnessStops (budget exhausted)
     v
  stopped
```

The spec is organised by **who acts**, and that organisation is the point:

```tla
\* ---- The model: unconstrained -------------------------------------------
ModelRequestsTool(t) == ...
ModelFinishes == ...

\* ---- The harness: deterministic code under our control ------------------
HarnessRuns ==
    /\ phase = "checking"
    /\ request \in Allowed
    /\ executed' = executed \cup {request}
    /\ phase' = "running"
    /\ UNCHANGED <<request, steps>>

HarnessRejects ==
    /\ phase = "checking"
    /\ request \notin Allowed
    /\ request' = NoTool
    /\ phase' = "thinking"
    /\ UNCHANGED <<steps, executed>>

HarnessStops ==
    /\ phase = "thinking"
    /\ ~BudgetLeft
    /\ phase' = "stopped"
    /\ UNCHANGED <<request, steps, executed>>
```

Notice `Tools` versus `Allowed`. The model may ask for **any** tool in
`Tools`, including ones the harness never offered — models do hallucinate
tool names, and attackers do suggest them. Only tools in `Allowed` run.

### Properties

```tla
OnlyAllowedToolsRun == executed \subseteq Allowed
WithinBudget        == steps <= MaxSteps
Terminates          == <>(phase \in {"done", "stopped"})
```

`executed` is a history variable (module 04): it exists so that the
property can talk about what has happened.

```sh
cd modules/11-llm-systems-as-state-machines
mise run tlc AgentLoop.tla
```

All three hold. Now ask what each one depends on.

### Termination is a harness property

```sh
mise run tlc AgentLoop.nobudget.cfg
```

With `EnforceBudget = FALSE`, `Terminates` fails. TLC shows a lasso: think,
request, run, return, think, request... for ever. Nothing is stuck; every
component is working perfectly; the model simply never says "done".

"The model will stop when the task is finished" is true nearly always and
is not a property of the system. The step budget is. This is the first
concrete instance of consequence 2 above.

### What the fairness assumption says

```tla
Spec == Init /\ [][Next]_vars /\ WF_vars(Next)
```

Weak fairness on `Next` says only: *the system does not hang.* The model
API returns, tools return, the harness runs its code. It says nothing about
**which** step is taken — in particular, nothing obliges the model to
choose `ModelFinishes`. Compare module 13, where assuming more than this
makes a broken design look correct.

In a real deployment "the model API returns" is itself enforced by a
timeout in the harness. Which is, again, the harness doing the work.

## Two finite-model tricks you will reuse

- **Budgets bound the state space.** `steps` counts up to `MaxSteps`; that
  is what makes the model finite. When `EnforceBudget` is FALSE the spec
  deliberately stops counting, so the state space stays finite even though
  behaviours are infinite. A counter you do not need for the property is a
  counter you should not have.
- **A boolean constant for each design decision.** `EnforceBudget` gives
  two models from one spec: the design and the same design with one
  safeguard removed. Every guardrail in Part III gets this treatment — it
  is mutation testing (module 10) built in, and it documents *why* the
  safeguard exists.

## Checkpoints

<details><summary>Why does the spec let the model request tools that are not in Allowed?</summary>

Because a real model can emit any tool name: a hallucinated one, one from an
earlier conversation, one an attacker suggested. If the spec only let the
model ask for allowed tools, `OnlyAllowedToolsRun` would hold trivially and
tell you nothing about whether the harness checks.

</details>

<details><summary>Could you prove "the agent answers the user's question correctly"?</summary>

Not with this approach. It depends on what the model outputs, which the
spec deliberately leaves arbitrary. You verify the envelope (never / always
/ at most), not the quality.

</details>

<details><summary>If the harness enforces a wall-clock timeout instead of a step budget, how would you model it?</summary>

As an action `HarnessStops` with no guard on steps: it may fire at any
moment (module 07's treatment of timeouts). For termination you then need
fairness on that action specifically — "the timer does eventually fire" —
which is a defensible assumption about a clock, unlike assumptions about a
model.

</details>

## Key takeaways

- Verify the system around the model, treating the model as able to do
  anything its interface allows.
- Guarantees proved that way hold for every model and every prompt, and
  are necessarily enforced by harness code.
- You can prove envelopes — never, always, at most — not usefulness.
- Termination needs a budget or a timeout. Hoping the model stops is not a
  design.
- An agent system is modules 05–09 again. Reuse everything.

**Next:** [homework](homework.md), [quiz](quiz.md), then
[module 12](../12-guardrails/README.md).
