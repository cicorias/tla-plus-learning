# Module 01 — States and behaviours

> **Part I** · about 2 hours · prerequisite: [module 00](../00-orientation/README.md)

## Overview

Every system in this course — a traffic light, a bank, Paxos, an LLM agent —
is described the same way: *what can the state be, where does it start, and
what steps are allowed?* This module teaches that one idea using the simplest
system we could think of, and gets you running TLC and reading its output.

## You will learn

- The vocabulary: **state**, **step**, **behaviour**, **state space**
- How to read a small TLA+ module line by line
- What `=` and `'` (prime) mean — and that neither is an assignment
- How to run TLC and read an error trace

## A system is a state machine

A **state** is a snapshot of everything that matters about a system at one
instant. For a traffic light the only thing that matters is its colour, so a
state is one of `red`, `green`, `yellow`.

A **step** is a move from one state to the next. Our light allows exactly
three: red→green, green→yellow, yellow→red.

A **behaviour** is an endless sequence of states, each one following from the
last by an allowed step:

```
red -> green -> yellow -> red -> green -> ...
```

The **state space** is the set of all states that some behaviour can reach.
Here it has three states. For real designs it has millions, which is why we
let a machine walk through it.

```
        +-------+      +-------+      +--------+
  ----> |  red  | ---> | green | ---> | yellow |
        +-------+      +-------+      +--------+
            ^                              |
            +------------------------------+
```

## The spec

Open [`TrafficLight.tla`](TrafficLight.tla). Stripped of comments it is:

```tla
---------------------------- MODULE TrafficLight ----------------------------
VARIABLE light

Colors == {"red", "green", "yellow"}

Init == light = "red"

Next ==
    \/ light = "red"    /\ light' = "green"
    \/ light = "green"  /\ light' = "yellow"
    \/ light = "yellow" /\ light' = "red"

Spec == Init /\ [][Next]_light

TypeOK == light \in Colors
=============================================================================
```

Line by line:

| Text | Read it as |
|---|---|
| `---- MODULE TrafficLight ----` | The module's name. It must match the file name. |
| `VARIABLE light` | The state consists of one value, called `light`. |
| `Colors == {...}` | A *definition*. `==` means "is defined as". `{...}` is a set. |
| `Init == light = "red"` | `Init` is the statement "light equals red". It is true of exactly one state, so that is where behaviours start. |
| `/\` and `\/` | **and**, **or**. (They are meant to look like ∧ and ∨.) |
| `light'` | The value of `light` in the **next** state. |
| `Next` | A statement about *two* states — now and next. It is true of a pair exactly when that pair is an allowed step. |
| `Spec` | "Start in `Init`; every step satisfies `Next`." The odd-looking `[][...]_light` is explained in module 03. |
| `TypeOK == light \in Colors` | A property: `light` is always one of the three colours. `\in` means "is an element of". |
| `====` | End of module. |

### The idea that trips everyone up

`light' = "green"` is **not an assignment**. It is a statement that is true or
false. `Next` does not *do* anything; it *describes* which pairs of states
count as a step. TLC's job is to find all the next states that make `Next`
true.

Likewise `=` is plain mathematical equality, the kind that is symmetric:
`light = "red"` and `"red" = light` say the same thing. (Definitions use
`==`.)

## Run it

The module is half of what TLC needs. The other half is a **config file**
saying what to check. [`TrafficLight.cfg`](TrafficLight.cfg):

```
\* EXPECT: pass
SPECIFICATION Spec
INVARIANT TypeOK
```

An **invariant** is a property that must be true in *every reachable state*.
(`\*` starts a comment; the `EXPECT` line is this course's convention for
saying what the outcome should be.)

```sh
cd modules/01-states-and-behaviors
mise run tlc TrafficLight.tla
```

Near the end of the output:

```
Model checking completed. No error has been found.
4 states generated, 3 distinct states found, 0 states left on queue.
```

TLC found the 3 states and checked `TypeOK` in each. ("4 generated" because
it computed yellow→red and discovered it had seen red already.) The last
lines, added by this course's wrapper, compare the outcome with the `EXPECT`
line.

## Break it

You learn TLC by reading its complaints, so cause one. In `TrafficLight.tla`
change the last line of `Next` to send yellow to `"blue"`, and run again:

```
Error: Invariant TypeOK is violated.
Error: The behavior up to this point is:
State 1: <Initial predicate>
light = "red"

State 2: <Next line 16, col 8 to line 16, col 43 of module TrafficLight>
light = "green"

State 3: <Next line 17, col 8 to line 17, col 44 of module TrafficLight>
light = "yellow"

State 4: <Next line 18, col 8 to line 18, col 42 of module TrafficLight>
light = "blue"
```

This is an **error trace**: a behaviour, from an initial state, to a state
that breaks the invariant. Each state names the part of `Next` that produced
it. TLC searches breadth-first, so the trace is as short as possible — a
gift you will appreciate in later modules. Put the spec back when you are
done.

## Checkpoints

<details><summary>How many behaviours does TrafficLight have?</summary>

One (ignoring steps where nothing changes, which module 03 discusses): there
is one initial state, and each state has exactly one successor.

</details>

<details><summary>What would TLC report if you deleted the third line of Next (yellow to red)?</summary>

A **deadlock**: in the state `yellow` no step is allowed. TLC treats a state
with no successor as an error by default. Try it — module 03 explains more.

</details>

<details><summary>Is <code>light = "red" /\ light = "green"</code> a valid Init?</summary>

It is a valid formula, but it is true of *no* state, so the spec has no
behaviours at all. TLC does not call that an error: it reports
`0 distinct states found` and `No error has been found`. Nothing was checked,
and nothing failed. Get into the habit of glancing at the state count — a
"pass" over zero states is worthless. (Module 10 is about exactly this kind
of hollow success.)

</details>

## Key takeaways

- State = snapshot. Step = pair of states. Behaviour = infinite sequence of
  states.
- `Init` picks the starting states; `Next` says which steps are allowed;
  unprimed means now, primed means next.
- Nothing in a spec is an instruction. Everything is a statement that is true
  or false.
- An invariant must hold in every reachable state; TLC shows the shortest
  path to a violation.

**Next:** [homework](homework.md), [quiz](quiz.md), then
[module 02](../02-math-toolkit/README.md).
