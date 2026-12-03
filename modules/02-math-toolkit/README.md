# Module 02 — The maths toolkit

> **Part I** · about 3 hours · prerequisite: [module 01](../01-states-and-behaviors/README.md)

## Overview

TLA+ describes states with ordinary mathematics: logic and sets. If you can
read `if (a && !b)` you already know half of it. This module covers the rest,
using a "scratchpad" spec in which TLC evaluates expressions for you, so you
can test your understanding one line at a time.

## You will learn

- The logical operators, especially **implies** (`=>`), the one people get wrong
- Sets: membership, union, intersection, difference, subsets, ranges
- Building sets by filtering and mapping
- The quantifiers **for all** (`\A`) and **there exists** (`\E`)
- `CHOOSE`, `IF`, `LET` and definitions with parameters

## The scratchpad

[`Playground.tla`](Playground.tla) has no variables and no steps. It is a
list of claims:

```tla
ASSUME {1, 2} \cup {2, 3} = {1, 2, 3}
```

`ASSUME` states something that must be true. TLC evaluates every `ASSUME`
and reports any that is false. Run it now, and keep it open while you read:

```sh
cd modules/02-math-toolkit
mise run tlc Playground.tla
```

Whenever a paragraph below surprises you, add an `ASSUME` and see.

## Logic

| ASCII | Maths | Meaning | Like |
|---|---|---|---|
| `/\` | ∧ | and | `&&` |
| `\/` | ∨ | or | `\|\|` |
| `~` | ¬ | not | `!` |
| `=>` | ⇒ | implies | — |
| `<=>` | ⇔ | if and only if | `==` on booleans |
| `=`, `/=` | =, ≠ | equals, not equals | `==`, `!=` |

The booleans are `TRUE` and `FALSE`.

### Implication

`A => B` reads "if A then B". It is false in exactly one case: A is true and
B is false.

| A | B | `A => B` |
|---|---|---|
| TRUE | TRUE | TRUE |
| TRUE | FALSE | **FALSE** |
| FALSE | TRUE | TRUE |
| FALSE | FALSE | TRUE |

The bottom two rows are what people forget. "If it rains, I carry an
umbrella" is not broken by a dry day. When the *if* part is false the
implication is true **whatever the rest says** — it holds *vacuously*.

This matters enormously in practice. Most invariants are implications
("if a node is leader, then ..."). If the *if* part can never be true —
perhaps because of a typo — the invariant can never fail, and TLC will
cheerfully report success. Module 10 teaches you to catch that.

`A => B` is the same as `~A \/ B`.

### Writing long formulas

TLA+ lets you write conjunctions and disjunctions as bulleted lists, with
indentation doing the job of parentheses:

```tla
/\ a
/\ \/ b
   \/ c
/\ d
```

means `a /\ (b \/ c) /\ d`. You saw this shape in `Next` in module 01.

## Sets

A set is a collection of distinct values with no order: `{1, 2, 2, 3}` and
`{3, 2, 1}` are the same set.

| ASCII | Maths | Meaning | Example (all TRUE) |
|---|---|---|---|
| `\in` | ∈ | is an element of | `2 \in {1, 2, 3}` |
| `\notin` | ∉ | is not an element of | `4 \notin {1, 2, 3}` |
| `\cup` | ∪ | union | `{1, 2} \cup {2, 3} = {1, 2, 3}` |
| `\cap` | ∩ | intersection | `{1, 2} \cap {2, 3} = {2}` |
| `\` | ∖ | difference | `{1, 2, 3} \ {2} = {1, 3}` |
| `\subseteq` | ⊆ | is a subset of | `{1, 2} \subseteq {1, 2, 3}` |
| `a..b` | | integers from a to b | `1..4 = {1, 2, 3, 4}` |
| `SUBSET S` | 𝒫(S) | all subsets of S | `SUBSET {1, 2} = {{}, {1}, {2}, {1, 2}}` |
| `UNION S` | ⋃ | flatten a set of sets | `UNION {{1}, {2, 3}} = {1, 2, 3}` |
| `Cardinality(S)` | \|S\| | number of elements | `Cardinality({"a", "b"}) = 2` |

Arithmetic and `..` come from the standard module `Naturals` (or `Integers`
if you need negative numbers); `Cardinality` comes from `FiniteSets`. You
import them with `EXTENDS Naturals, FiniteSets` at the top of a module.

Sets can contain anything, including other sets — and one set may mix
numbers, strings and sets. There are no types in TLA+. That is why nearly
every spec defines a `TypeOK` invariant: it is how you catch the mistake a
type checker would have caught.

### Building sets

Two notations do the work of `filter` and `map`:

```tla
{x \in 1..10 : x % 2 = 0}      \* filter: the x in 1..10 such that x is even
{x * x : x \in 1..4}           \* map: x squared, for each x in 1..4
```

Tell them apart by what comes before the colon: `x \in S` (filter) or an
expression (map).

## Quantifiers

```tla
\A x \in S : P(x)      \* for all x in S, P(x) holds
\E x \in S : P(x)      \* there exists an x in S for which P(x) holds
```

`\A` is a big "and" over the set; `\E` is a big "or". Two facts to remember:

- Over the **empty set**, `\A` is TRUE (nothing can contradict it) and `\E`
  is FALSE (there is nothing to exhibit).
- They are each other's negation: `~(\A x \in S : P(x))` is the same as
  `\E x \in S : ~P(x)`.

`\E` will soon have a second job. In `Next`, `\E p \in Procs : Step(p)`
means "some process takes a step" — it is how you say *any of these may
happen*, which is the source of all the nondeterminism in a spec.

## CHOOSE

```tla
CHOOSE x \in S : P(x)
```

is *some* x in S satisfying P. If there are several, you get one of them —
always the same one, but you do not get to know which. So use `CHOOSE` only
when the answer is unique or you genuinely do not care:

```tla
Max(S) == CHOOSE m \in S : \A x \in S : x <= m
```

`CHOOSE` is **not** random and not nondeterministic: it does not create
several possible behaviours. For "any of these could happen", use `\E`.

## Definitions, IF and LET

Definitions may take parameters; a definition with parameters is called an
**operator**:

```tla
IsPrime(n) == n > 1 /\ \A d \in 2..(n - 1) : n % d /= 0
```

`IF c THEN a ELSE b` is an expression (both branches required), and
`LET name == value IN expression` gives a local name:

```tla
Abs(a, b) == IF a > b THEN a - b ELSE b - a
ASSUME LET s == {1, 2, 3} IN Cardinality(s \X s) = 9
```

(`\X` is the Cartesian product: all pairs.)

## Checkpoints

Predict, then add each as an `ASSUME` in `Playground.tla` to check.

<details><summary><code>(1 = 2) => (2 + 2 = 5)</code></summary>

TRUE. The *if* part is false, so the implication holds vacuously.

</details>

<details><summary><code>\A x \in {} : x > 100</code></summary>

TRUE — `\A` over the empty set is always true.

</details>

<details><summary><code>{x \in 1..6 : x > 2} \cap {x * 2 : x \in 1..3}</code></summary>

`{3, 4, 5, 6} \cap {2, 4, 6} = {4, 6}`.

</details>

<details><summary><code>Cardinality(SUBSET (1..4))</code></summary>

16. A set with n elements has 2ⁿ subsets. Remember this number when you put
`SUBSET` in a spec: it is the usual source of state explosion.

</details>

## Key takeaways

- An implication with a false *if* part is true. Vacuous truth is the number
  one cause of specs that pass without checking anything.
- Sets are unordered and untyped; build them with filter and map notation.
- `\A` = for all, `\E` = there exists; over an empty set they are TRUE and
  FALSE respectively.
- `\E` expresses "any of these"; `CHOOSE` picks one fixed value.

**Next:** [homework](homework.md), [quiz](quiz.md), then
[module 03](../03-actions-and-invariants/README.md).
