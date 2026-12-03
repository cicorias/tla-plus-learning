# Module 03 — Actions and invariants

> **Part I** · about 3 hours · prerequisite: [module 02](../02-math-toolkit/README.md)

## Overview

Module 01 had one variable and one path. Real specs have several variables
and many possible steps from each state. This module shows how to organise
`Next` into named **actions**, what `UNCHANGED`, **stuttering** and
**deadlock** mean, and a trick that turns the model checker into a puzzle
solver.

## You will learn

- How to split `Next` into actions with **guards** and **effects**
- Why every action must say what happens to *every* variable
- What `[][Next]_vars` means, and why specs allow steps that change nothing
- What a deadlock is, and when it is a bug
- How to use a false invariant to make TLC find a path for you

## The Die Hard puzzle

In *Die Hard with a Vengeance* the heroes must put exactly 4 gallons of water
on a scale, using a 3-gallon jug, a 5-gallon jug and a fountain. Open
[`DieHard.tla`](DieHard.tla).

The state is two numbers:

```tla
VARIABLES small, big

TypeOK ==
    /\ small \in 0..3
    /\ big   \in 0..5

Init ==
    /\ small = 0
    /\ big   = 0
```

There are six things you can do, and each becomes an **action** — a named
formula describing one kind of step:

```tla
FillSmall  == small' = 3 /\ big' = big
FillBig    == big' = 5   /\ small' = small
EmptySmall == small' = 0 /\ big' = big
EmptyBig   == big' = 0   /\ small' = small

SmallToBig ==
    LET poured == Min(small, 5 - big)
    IN  /\ big'   = big + poured
        /\ small' = small - poured
```

`Next` is simply "any one of them":

```tla
Next == FillSmall \/ FillBig \/ EmptySmall \/ EmptyBig \/ SmallToBig \/ BigToSmall
```

That `\/` is where nondeterminism comes from. From each state TLC tries
every action, so it explores every sequence of moves.

### Say what does not change

Look at `FillSmall` again: `small' = 3 /\ big' = big`. Why mention `big`?

Because an action is a formula about the next state, and a formula that does
not mention `big'` places **no restriction on it**. `small' = 3` alone would
mean "small becomes 3 and big becomes *anything whatsoever*". TLC refuses to
guess and reports an error like:

```
Error: Successor state is not completely specified by the next-state action.
The following variable is not assigned: big.
```

The shorthand for "stays the same" is `UNCHANGED`:

```tla
FillSmall == small' = 3 /\ UNCHANGED big
TakeGoat  == ... /\ UNCHANGED <<wolf, cabbage>>      \* several at once
```

(`<<a, b>>` is a tuple; `UNCHANGED <<a, b>>` means `a' = a /\ b' = b`.)

## Using the checker as a solver

How do you ask "can `big` ever be 4?" Claim the opposite and let TLC prove
you wrong:

```tla
NotSolved == big /= 4
```

[`DieHard.solve.cfg`](DieHard.solve.cfg) checks `NotSolved` as an invariant.

```sh
cd modules/03-actions-and-invariants
mise run tlc DieHard.solve.cfg
```

```
Error: Invariant NotSolved is violated.
State 1: big = 0, small = 0
State 2: <FillBig ...>      big = 5, small = 0
State 3: <BigToSmall ...>   big = 2, small = 3
State 4: <EmptySmall ...>   big = 2, small = 0
State 5: <BigToSmall ...>   big = 0, small = 2
State 6: <FillBig ...>      big = 5, small = 2
State 7: <BigToSmall ...>   big = 4, small = 3
```

(From here on, lessons show traces in this abbreviated form. TLC prints each
state in full, with the line number of the action that produced it.)

The "error" is the solution, and because TLC searches breadth-first it is a
shortest one. You will use this technique constantly, under the name
**witness**: to show that something *can* happen, assert that it cannot.

## Guards and effects

Most actions have a condition on the *current* state. [`Countdown.tla`](Countdown.tla):

```tla
Tick == n > 0 /\ n' = n - 1
```

- `n > 0` mentions no primed variable. It is the **guard** (or *enabling
  condition*): the action can only happen in states where it is true. An
  action whose guard holds is **enabled**.
- `n' = n - 1` is the **effect**.

There is no special syntax for this; a guard is just a conjunct without
primes. By convention guards come first.

## Deadlock

```sh
mise run tlc Countdown.tla
```

```
Error: Deadlock reached.
State 4: n = 0
```

A **deadlock** is a reachable state in which no action is enabled. TLC
reports it by default, because in a system that is supposed to run for ever
(a server, a protocol) being stuck is usually a bug.

For a system that is *supposed* to stop, you have two choices:

1. Tell TLC not to check: `CHECK_DEADLOCK FALSE` in the config file (see
   [`Countdown.done.cfg`](Countdown.done.cfg)).
2. Add an explicit "finished" action that changes nothing:
   `Done == n = 0 /\ UNCHANGED n`. Now the final state has a successor
   (itself).

The course uses the first for bounded models and the second when being
finished is part of the design.

## Stuttering, and what `[][Next]_vars` means

The specification formula in every module so far has had this shape:

```tla
Spec == Init /\ [][Next]_<<small, big>>
```

- `[]` means **always** ("in every step of the behaviour").
- `[Next]_v` means "**either** a `Next` step **or** a step that leaves `v`
  unchanged".

So `Spec` reads: *the first state satisfies `Init`, and every step is either
a `Next` step or changes nothing.* A step that changes nothing is called a
**stuttering step**.

Why allow them on purpose? Two reasons.

1. **Honesty.** A spec cannot force the world to act. Machines pause;
   processes are not scheduled; nobody presses the button. A spec that
   forbade pauses would describe a system that does not exist.
2. **Refinement.** A detailed spec takes many small steps where an abstract
   one takes a single step. From the abstract spec's point of view the extra
   steps change nothing it can see — they are stuttering steps. Allowing
   them is what lets one spec *implement* another (module 08).

The consequence: a `Spec` of this shape can only promise that bad things
never happen. It cannot promise that anything *does* happen, because "sit
still for ever" is always allowed. Promising progress needs **fairness**,
which is module 06.

Convention: define `vars == <<small, big>>` once and write `[][Next]_vars`.

## Checkpoints

<details><summary>In DieHard, TLC finds 16 distinct states. The type invariant allows 4 × 6 = 24. Why the difference?</summary>

Not every combination is reachable. For example `small = 1, big = 1` cannot
be produced by any sequence of fills, empties and pours. An invariant is
checked only on reachable states.

</details>

<details><summary>What does the action <code>x' = x + 1 /\ x' = 5</code> allow?</summary>

Exactly one step: from x = 4 to x = 5. Both conjuncts must hold, so
`x' = 5` and `x' = x + 1` together force x = 4. A constraint on the next
state can act as a guard on the current one.

</details>

<details><summary>You forget to list an action in Next. What happens?</summary>

Nothing complains. The step simply never occurs, fewer states are reachable,
and invariants may pass that should fail. A missing action is one of the
hardest spec bugs to notice — witnesses (module 10) are the defence.

</details>

## Key takeaways

- `Next` is a disjunction of actions; each action = guard (no primes) +
  effect (primes).
- Every action must determine every variable; use `UNCHANGED` for the rest.
- A deadlock is a state with no enabled action. Decide whether stopping is
  intended.
- `[][Next]_vars` allows stuttering, so it expresses safety only.
- To find out whether something is reachable, assert that it is not.

**Next:** [homework](homework.md), [quiz](quiz.md), then
[module 04](../04-data-structures/README.md).
