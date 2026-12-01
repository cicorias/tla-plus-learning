# Module 06 — Liveness and fairness

> **Part I** · about 4 hours · prerequisite: [module 05](../05-concurrency-and-pluscal/README.md)

## Overview

Everything so far has been about bad things never happening. A system that
does nothing at all satisfies every such property. This module is about the
other half of correctness — that good things *do* happen — and about the
assumptions you must state before you are entitled to claim it.

This is the conceptually hardest module of Part I. Take it slowly; the ideas
come back in every later module.

## You will learn

- The difference between **safety** and **liveness** properties
- The temporal operators `[]` (always), `<>` (eventually), `~>` (leads to)
- Why liveness properties fail without **fairness**
- **Weak** versus **strong** fairness, and how to choose
- How to read a liveness counterexample (a *lasso*)

## Safety and liveness

| | Safety | Liveness |
|---|---|---|
| Slogan | "Nothing bad ever happens" | "Something good eventually happens" |
| Examples | No two processes in the critical section. Balance never negative. | Every request gets a reply. The light eventually turns green. |
| A violation is... | a **finite** trace ending in a bad state | an **infinite** behaviour in which the good thing never comes |
| Checked as | `INVARIANT` | `PROPERTY` |

The test: *can you point at the moment it went wrong?* If yes, it is safety.
If the only complaint is "I have waited for ever and it still has not
happened", it is liveness.

Every specification needs both. Safety alone is satisfied by a system that
is switched off. Liveness alone is satisfied by a system that replies to
every request with garbage.

## Temporal operators

A temporal formula is true or false of a whole **behaviour** (an infinite
sequence of states), not of a single state.

| Formula | Read | True of a behaviour when |
|---|---|---|
| `[]P` | always P | P holds in every state |
| `<>P` | eventually P | P holds in at least one state |
| `P ~> Q` | P leads to Q | whenever P holds, Q holds then or later |
| `[]<>P` | infinitely often P | P keeps coming back, for ever |
| `<>[]P` | eventually always P | from some point on, P holds for ever |

`P ~> Q` is the workhorse: "every request is eventually answered" is
`requested ~> answered`. It is shorthand for `[](P => <>Q)`.

Note that "eventually" carries no deadline. `<>P` is satisfied if P happens
after a billion steps. TLA+ liveness is about *whether*, never *how soon*.

## Liveness needs fairness

[`LiveLight.tla`](LiveLight.tla) is the traffic light from module 01 with
one property added:

```tla
EventuallyGreen == <>(light = "green")
```

Surely true? Check it against the spec you already know:

```sh
cd modules/06-liveness-and-fairness
mise run tlc LiveLight.unfair.cfg
```

```
Error: Temporal properties were violated.
State 1: <Initial predicate>
light = "red"

State 2: Stuttering
```

`Spec == Init /\ [][Next]_light` allows stuttering steps (module 03), so
"stay red for ever" is a legal behaviour, and in that behaviour the light is
never green. TLC is right.

To claim that something eventually happens we must *assume* that the system
does not simply stop. That assumption is called **fairness**, and it is part
of the spec:

```tla
FairSpec == Spec /\ WF_light(Next)
```

`WF_light(Next)` — **weak fairness** — says: *if a `Next` step is possible
continuously, for ever, then eventually one is taken.* With it,
`LiveLight.cfg` passes all three of these:

```tla
EventuallyGreen      == <>(light = "green")
GreenInfinitelyOften == []<>(light = "green")
RedLeadsToGreen      == (light = "red") ~> (light = "green")
```

and [`LiveLight.settle.cfg`](LiveLight.settle.cfg) shows that `<>[]` is a
different claim from `[]<>`: the light is green infinitely often, but it
never *stays* green.

### Fairness is an assumption about the world

This point is easy to nod along to and hard to absorb, so here it is plainly.
A fairness condition does not make your system live. It says: *I am only
interested in behaviours where the scheduler / the network / the operator
does not abandon this action for ever.* If the real environment does not
honour that, your liveness proof says nothing about reality.

So every fairness condition should be something you could defend out loud:
"the OS scheduler runs every runnable thread eventually" — fine. "The lossy
network eventually delivers a message if we keep sending" — fine, usually.
"The LLM eventually decides to finish the task" — you will see in module 13
why that one is not fine.

## Weak versus strong fairness

An action is **enabled** in a state if it could happen there (its guard is
true).

| | Promise | In words |
|---|---|---|
| `WF_vars(A)` weak | If A is enabled **continuously**, it eventually happens | "A cannot be ignored for ever while it is waiting" |
| `SF_vars(A)` strong | If A is enabled **again and again**, it eventually happens | "A cannot be unlucky for ever" |

The difference only shows when an action's guard flickers on and off.
[`Semaphore.tla`](Semaphore.tla) has processes competing for one lock:

```tla
Acquire(p) ==
    /\ pc[p] = "waiting"
    /\ free
    /\ free' = FALSE
    /\ pc' = [pc EXCEPT ![p] = "critical"]
```

`Acquire(p2)` is enabled only while the lock is free. Suppose p1 takes the
lock, releases it, and takes it again before p2 gets a look in — for ever.
Each time p1 holds the lock, `Acquire(p2)` is *disabled*. It is never
enabled **continuously**, so weak fairness promises p2 nothing:

```sh
mise run tlc Semaphore.weak.cfg        # NoStarvation FAILS under weak fairness
mise run tlc Semaphore.progress.cfg    # ...but SomeoneGetsIn holds
mise run tlc Semaphore.cfg             # NoStarvation holds under strong fairness
```

```tla
SomeoneGetsIn == (\E p \in Procs : pc[p] = "waiting") ~> (\E p \in Procs : pc[p] = "critical")
NoStarvation  == \A p \in Procs : (pc[p] = "waiting") ~> (pc[p] = "critical")
```

`SomeoneGetsIn` is **deadlock freedom**: the system as a whole makes
progress. `NoStarvation` is the stronger promise that *each* process does.
Weak fairness gives the first; only strong fairness gives the second.

Rule of thumb: start with weak fairness. Reach for strong fairness only when
the counterexample shows an action being enabled, disabled, enabled,
disabled... and you can justify that the real system will not be that
unlucky for ever.

Also note what is *not* fair: `Request(p)` has no fairness condition at all.
Nobody is obliged to want the lock. Fairness goes on the actions the system
is *responsible* for.

## Reading a liveness counterexample

A liveness violation is an infinite behaviour, which TLC prints as a finite
prefix plus a loop — a **lasso**:

```
State 1 ... State 5        the path into the loop
Back to state 3            ...and round again, for ever
```

or `Stuttering` if the loop is "nothing happens". To understand it, ask:
*which action that I expected to happen is being skipped on every lap, and
why does my fairness condition not force it?*

Unlike safety traces, liveness traces are **not** guaranteed to be the
shortest possible.

## Fairness in PlusCal

Writing `fair process` gives weak fairness to every step of that process
(`fair+ process` gives strong). The `Peterson.tla` solution from module 05
uses it, and checks:

```tla
NoStarvation == \A p \in Procs : (pc[p] = "Raise") ~> (pc[p] = "CS")
```

Go back and run it now that you can read it.

## Checkpoints

<details><summary>Safety or liveness: "a message is never delivered twice"?</summary>

Safety. The second delivery is a specific moment at which it went wrong.

</details>

<details><summary>Safety or liveness: "the system responds within 5 steps"?</summary>

Safety — surprising, but apply the test: at step 6 with no response you can
point at the violation. Deadlines turn liveness into safety.

</details>

<details><summary>Under FairSpec, is <code>&lt;&gt;[](light /= "red")</code> true?</summary>

No. The light returns to red on every lap, so there is no point after which
it is never red.

</details>

<details><summary>Why not put strong fairness on everything, to be safe?</summary>

Because fairness is an assumption, and stronger assumptions make weaker
theorems. A property proved under strong fairness tells you nothing about a
system whose scheduler is merely weakly fair. (It is also slower to check.)

</details>

## Key takeaways

- Safety: a finite trace shows the violation. Liveness: only an infinite
  behaviour does.
- `[]` always, `<>` eventually, `~>` leads to. `[]<>` and `<>[]` are
  different.
- Without fairness every liveness property fails, because stuttering for
  ever is allowed.
- Weak fairness: continuously enabled ⇒ eventually taken. Strong fairness:
  repeatedly enabled ⇒ eventually taken.
- Fairness conditions are assumptions about the environment. Only write the
  ones you can defend.

**Next:** [homework](homework.md), [quiz](quiz.md), then Part II:
[module 07](../07-messages-and-failures/README.md).
