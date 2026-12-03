# Module 10 — Model-checking craft

> **Part II** · about 4 hours · prerequisite: [module 09](../09-consensus/README.md)

## Overview

You can now write specs. This module is about writing specs you can
*trust*, and checking them before the heat death of the universe. It covers
the two practical problems every TLA+ user meets: a model that is too big
to check, and — more dangerous — a model that passes for the wrong reason.

## You will learn

- How to tell whether a passing check means anything
- **Witnesses**, sanity invariants and mutation: three ways to distrust a
  green result
- Where state explosion comes from, and five ways to tame it
- **Model values** and **symmetry**
- **State constraints** and simulation mode
- A workflow for specifying a real system, and where TLC's reach ends

## Green for no reason

[`JobQueue.tla`](JobQueue.tla) models workers taking jobs from a queue. A
worker runs one job at a time; if it crashes, its job goes back on the
queue. It has sensible invariants and they pass:

```sh
cd modules/10-model-checking-craft
mise run tlc JobQueue.tla
```

```
Model checking completed. No error has been found.
1387 states generated, 531 distinct states found
```

The spec contains two mistakes. Neither is exotic; both are the kind you
will make this month. How would you find out?

### Habit 1: witnesses

For every interesting thing the system is supposed to be able to do, assert
that it cannot, and expect TLC to disagree. A job queue should be able to
finish its jobs:

```tla
AllDone      == \A j \in Jobs : status[j] = "done"
NeverAllDone == ~AllDone
```

```sh
mise run tlc JobQueue.witness.cfg
```

`No error has been found.` — which here is terrible news. With two workers
and three jobs, there is *no behaviour* in which all jobs complete. The
system is broken in a way no safety invariant can see, because a system
that cannot make progress never does anything wrong.

(Find the cause before reading on. Hint: what does a worker need in order
to claim a second job?)

### Habit 2: check that your invariants can fail

```tla
DoneJobsReleased ==
    \A j \in Jobs : status[j] = "complete" => owner[j] = NoOwner
```

The spec uses the status `"done"`. This invariant says `"complete"`. The
*if* part is never true, so the invariant is **vacuously** true (module 02)
and would pass for any spec whatsoever.

Ways to catch this:

- **Mutate the spec.** Break the thing the invariant protects — here, make
  `Finish` do something silly — and confirm the invariant now fails. An
  invariant that survives the bug it was written for is not checking it.
- **Witness the antecedent.** For an invariant `A => B`, check `~A` as an
  invariant and expect a violation. If `A` is unreachable, you have found
  the problem.
- **Write `TypeOK` tightly.** It cannot catch a typo in a *property*, but
  `status \in [Jobs -> {"queued", "running", "done"}]` does catch the
  commoner typo in an *action*.

Fixing the typo makes `DoneJobsReleased` fail, exposing the real bug:
`Finish` marks the job done but never clears `owner`, so the worker stays
"busy" for ever. Two mistakes were hiding each other. The corrected spec is
the homework solution.

### Habit 3: look at the numbers

TLC's last lines are data. Read them every time.

| Signal | What it may mean |
|---|---|
| `0 distinct states` or `1 distinct state` | `Init` is unsatisfiable or nothing is enabled |
| Far fewer states than you estimated | a guard is too strong; an action is missing from `Next` |
| Depth much smaller than expected | behaviours end early — the same causes |
| State count does not change when you enlarge a constant | that constant is not really used |

## State explosion

The number of states is, roughly, the product of the number of values each
variable can take. Each new process, message or counter value multiplies
it. From module 09's leader election:

| Servers | MaxTerm | Distinct states |
|---|---|---|
| 3 | 2 | 1,586 |
| 3 | 3 | 6,871 |
| 4 | 2 | 30,829 |

One more server: ×19. This is **state explosion**, and it is the central
practical constraint of model checking. Five tools, in the order you should
reach for them.

### 1. Smaller models

The most effective tool is restraint. Most design bugs need only a handful
of participants: two leaders need two candidates and one shared voter, so 3
servers; the lost update needs 2 processes. Ask "what is the smallest
configuration that could show this bug?" and check that. Then one size up,
for confidence.

### 2. Abstraction

Leave out what cannot affect the property. `Payment.tla` (module 07) has no
card number, no amount and no customer — a single counter. Model *data* as
"a value from a small set" and *computation* as "some result". The less the
spec says, the fewer states it has, and the more designs it covers.

### 3. Model values and symmetry

So far constants like `Servers` have been sets of strings. A config can
instead use **model values**: bare names with no quotes.

```
CONSTANTS Servers = {s1, s2, s3}
```

A model value is an opaque token, equal only to itself. Beyond avoiding
accidental string comparisons, model values make **symmetry reduction**
possible. If the spec treats all servers alike, then a state and the same
state with s1 and s2 swapped are equivalent, and TLC need only explore one
of them:

```tla
ServerSymmetry == Permutations(Servers)     \* needs EXTENDS TLC
```

```
SYMMETRY ServerSymmetry
```

```sh
mise run tlc ../09-consensus/LeaderElection.sym.cfg
```

| Servers | Without symmetry | With symmetry |
|---|---|---|
| 3 | 1,586 | 292 |
| 4 | 30,829 | 1,530 |

Up to a factor of n! for n interchangeable values. Two cautions:

- Symmetry is only sound if the spec really is symmetric. A spec that
  breaks ties with `CHOOSE` or compares server ids with `<` is not.
- **Do not use symmetry when checking liveness.** TLC may miss violations.
  Use it for invariants only.

### 4. State constraints

`JobQueue` counts `attempts[j]`, which grows without bound (crash, retry,
crash...). An unbounded variable means an infinite state space. A **state
constraint** tells TLC to stop exploring past states that violate it:

```tla
AttemptsBounded == \A j \in Jobs : attempts[j] <= 2
```

```
CONSTRAINT AttemptsBounded
```

States with `attempts[j] = 3` are generated but their successors are not.
You are checking "all behaviours within the bound" — a statement about the
*model*, not a change to the *spec*.

Caution: constraints can make liveness checks misleading, since behaviours
are cut off rather than completed. Prefer a guard in the spec (as `MaxTerm`
does) when liveness matters.

### 5. Simulation

When a model is too big to exhaust, TLC can run random behaviours instead:

```sh
mise run tlc ../09-consensus/LeaderElection.amnesia.cfg -- -simulate num=2000 -depth 30
```

Simulation finds bugs (it finds this one almost at once) but its silence
proves nothing, and its traces are not minimal. Use it as a smoke test on
models too large to check exhaustively, after exhaustively checking a small
one.

Arguments after `--` are passed to TLC unchanged. Others worth knowing:
`-workers N`, `-depth N` (simulation) and `-continue` (keep going after the
first violation).

## A workflow for real systems

1. **Write down the properties first**, in English. If you cannot say what
   "correct" means, no tool will help.
2. **Choose the level of abstraction.** What are the actors, what do they
   exchange, what can fail? Leave out everything else.
3. **Write the smallest spec** that has those actors. `TypeOK` first.
4. **Witness everything**: each action fires; each interesting state is
   reachable.
5. **Add invariants**; mutate to confirm each can fail.
6. **Add failures one at a time** — loss, duplication, crash, restart —
   re-checking after each.
7. **Then liveness**, with fairness you can defend.
8. **Grow the model** one notch and check again.
9. **Keep the spec alive**: when the design changes, change the spec first.

## Where TLC stops

- **TLC checks the model, not the system.** A property verified for 3
  servers is evidence about 30, not proof. Proof for all sizes needs
  **TLAPS**, the TLA+ proof system — a much larger investment.
- **The spec is not the code.** Closing that gap is done with code review
  against the spec, tests derived from traces, and conformance checking
  (replaying implementation logs against the spec).
- **Other checkers exist.** **Apalache** checks TLA+ symbolically with an
  SMT solver, which handles some specs TLC cannot (large data domains) and
  verifies inductive invariants. Module 14 surveys alternatives.

None of that should discourage you. The overwhelming majority of the value
comes from the first week: writing the design down precisely and letting a
machine look for holes.

## Checkpoints

<details><summary>An invariant <code>A => B</code> passes. Name two reasons that could be bad news.</summary>

`A` may be unreachable (vacuous truth: a typo, or the scenario cannot occur
in the model), or the model may not contain the behaviour that would
violate it (an action is missing or over-guarded). Witness `A`; mutate the
spec.

</details>

<details><summary>Why is symmetry unsound if the spec says <code>CHOOSE s \in Servers : TRUE</code>?</summary>

`CHOOSE` always picks the same particular server, so that server is treated
differently from the others. Swapping it with another does not give an
equivalent state, and symmetry reduction may discard states that matter.

</details>

<details><summary>What is the difference between a guard <code>term[s] &lt; MaxTerm</code> and a CONSTRAINT with the same condition?</summary>

A guard is part of the spec: the behaviour is "the system stops timing out
at MaxTerm". A constraint is part of the model: the spec is unbounded, and
TLC simply declines to look further. Guards are visible to liveness
checking as real dead ends; constraints silently truncate.

</details>

## Key takeaways

- "No error" is a claim about your model. Distrust it until witnesses,
  mutations and the state count agree.
- Vacuous invariants and missing actions are the two great silent failures.
- Fight state explosion with small models and abstraction first; symmetry,
  constraints and simulation second.
- Never use symmetry with liveness.
- TLC verifies finite models of a design. That is less than a proof and far
  more than a review.

**Next:** [homework](homework.md), [quiz](quiz.md), then Part III:
[module 11](../11-llm-systems-as-state-machines/README.md).
