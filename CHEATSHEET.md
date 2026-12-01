# Cheat sheet

TLA+, PlusCal and TLC on one page. See the [glossary](GLOSSARY.md) for the
meaning of terms.

## Module skeleton

```tla
------------------------------ MODULE Name ------------------------------
EXTENDS Naturals, Sequences, FiniteSets, TLC

CONSTANTS Procs, Max
ASSUME Max \in Nat

VARIABLES x, pc
vars == <<x, pc>>

TypeOK == x \in 0..Max /\ pc \in [Procs -> {"a", "b"}]

Init == x = 0 /\ pc = [p \in Procs |-> "a"]

Step(p) ==
    /\ pc[p] = "a"                              \* guard
    /\ x' = x + 1                               \* effect
    /\ pc' = [pc EXCEPT ![p] = "b"]

Next == \E p \in Procs : Step(p)

Spec == Init /\ [][Next]_vars /\ WF_vars(Next)

Safe == x <= Max                                \* invariant
Live == <>(\A p \in Procs : pc[p] = "b")        \* temporal property
=========================================================================
```

The module name must equal the file name. `\*` comments a line;
`(* ... *)` comments a block.

## Logic

| Write | Means |
|---|---|
| `/\`  `\/`  `~` | and, or, not |
| `=>`  `<=>` | implies, if and only if |
| `=`  `/=` (or `#`) | equal, not equal |
| `TRUE`  `FALSE`  `BOOLEAN` | the booleans, and the set of both |
| `\A x \in S : P` | for all x in S, P |
| `\E x \in S : P` | for some x in S, P |
| `CHOOSE x \in S : P` | a fixed x in S satisfying P (deterministic) |
| `IF c THEN a ELSE b` | conditional expression |
| `CASE c1 -> a [] c2 -> b [] OTHER -> d` | multi-way conditional |
| `LET n == e IN body` | local definition |

`A => B` is false only when A is true and B is false. `\A` over an empty set
is TRUE.

## Sets

| Write | Means |
|---|---|
| `{1, 2, 3}`  `{}` | a set, the empty set |
| `x \in S`  `x \notin S` | membership |
| `S \cup T`  `S \cap T`  `S \ T` | union, intersection, difference |
| `S \subseteq T` | subset |
| `a..b` | integers from a to b |
| `{x \in S : P}` | filter |
| `{e : x \in S}` | map |
| `SUBSET S` | all subsets of S |
| `UNION S` | union of a set of sets |
| `S \X T` | all pairs `<<s, t>>` |
| `Cardinality(S)` | size (from `FiniteSets`) |
| `Nat`  `Int` | naturals, integers (infinite: fine in `\in`, not in `\E`) |

## Functions, records, sequences

| Write | Means |
|---|---|
| `[x \in S |-> e]` | the function mapping each x to e |
| `f[x]` | application |
| `DOMAIN f` | f's domain |
| `[S -> T]` | the set of all functions from S to T |
| `[f EXCEPT ![k] = v]` | f with one entry changed; `@` is the old value |
| `[a |-> 1, b |-> "x"]` | a record |
| `r.a` | field access |
| `[a : S, b : T]` | the set of all such records |
| `[r EXCEPT !.a = v]` | r with one field changed |
| `<<a, b, c>>` | a sequence / tuple (indexed from 1) |
| `Len(s)`  `Head(s)`  `Tail(s)` | length, first, all but first |
| `Append(s, e)`  `s \o t` | add at the end, concatenate |
| `SubSeq(s, m, n)` | elements m to n |
| `Seq(S)` | the set of all finite sequences over S |

## Actions and specifications

| Write | Means |
|---|---|
| `x'` | value of x in the next state |
| `UNCHANGED <<x, y>>` | `x' = x /\ y' = y` |
| `[A]_v` | A, or a step leaving v unchanged |
| `<<A>>_v` | A, and v changes |
| `ENABLED A` | A can happen in the current state |
| `Init /\ [][Next]_vars` | the standard safety specification |
| `WF_vars(A)` | weak fairness: continuously enabled ⇒ eventually taken |
| `SF_vars(A)` | strong fairness: repeatedly enabled ⇒ eventually taken |

## Temporal operators

| Write | Means |
|---|---|
| `[]P` | always P |
| `<>P` | eventually P |
| `P ~> Q` | whenever P, eventually Q |
| `[]<>P` | infinitely often P |
| `<>[]P` | eventually P for ever |
| `[][P => P']_vars` | step property: once P, always P |

## Modules

| Write | Means |
|---|---|
| `EXTENDS M1, M2` | include the definitions of other modules |
| `I == INSTANCE M` | import M under a name: `I!Op` |
| `INSTANCE M WITH a <- e` | substitute for M's constants and variables (refinement mapping) |
| `RECURSIVE Op(_, _)` | declare a recursive operator before defining it |
| `LOCAL Op == ...` | definition not exported |

## PlusCal (P-syntax)

```
(* --algorithm Name
variables x = 0, lock = FALSE;

define
  Inv == x >= 0
end define;

fair process worker \in Workers
variables tmp = 0;
begin
  Acquire:
    await ~lock;                    \* guard
    lock := TRUE;
  Work:
    either tmp := x; or skip; end either;
    with v \in 1..3 do x := x + v; end with;
  Loop:
    while x < 10 do
      x := x + 1;
    end while;
  Release:
    lock := FALSE;
end process;

end algorithm; *)
\* BEGIN TRANSLATION
\* END TRANSLATION
```

- Everything between two labels is one atomic step.
- `self` is the current process's identity; `pc[self]` its label;
  `"Done"` means finished.
- `fair process` = weak fairness on its steps; `fair+` = strong.
- Translate with `mise run pcal File.tla` after **every** edit.

## Config files (`.cfg`)

```
\* EXPECT: pass                       <- course convention, read by `mise run tlc`
SPECIFICATION Spec                    (or: INIT Init / NEXT Next)
CONSTANTS
    Procs = {"p1", "p2"}              strings
    Servers = {s1, s2, s3}            model values (opaque, equal only to themselves)
    Max = 3
    Quorums <- HalfQuorums            replace a definition for this model
INVARIANT TypeOK
INVARIANT Safe
PROPERTY Live                         temporal properties, including refinement
CONSTRAINT Bounded                    do not explore beyond states violating this
SYMMETRY Perms                        Perms == Permutations(Servers); not with liveness
CHECK_DEADLOCK FALSE                  stopping is intended
```

## Running things

| Command | Does |
|---|---|
| `mise run tlc Foo.tla` | check Foo.tla with Foo.cfg |
| `mise run tlc Foo.variant.cfg` | check Foo.tla with another config |
| `mise run tlc Foo.cfg -- -simulate num=1000 -depth 50` | random simulation |
| `mise run tlc Foo.cfg -- -workers 1` | any other TLC option after `--` |
| `mise run pcal Foo.tla` | translate PlusCal in place |
| `mise run trellis check a.trellis` | check a Trellis file |
| `mise run trellis compile a.trellis` | emit TLA+ from a Trellis file |
| `mise run quiz 07` / `mise run quiz final` | take a quiz |
| `mise run check [filter]` | verify everything in the course |
| `mise run doctor` | check the installation |

## Reading TLC's output

| Message | Meaning |
|---|---|
| `Model checking completed. No error has been found.` | every reachable state of *this model* satisfies what you asked |
| `N distinct states found` | read this every time; implausibly small means trouble |
| `Invariant X is violated.` + trace | shortest path to a bad state |
| `Deadlock reached.` | a state with no enabled action |
| `Temporal properties were violated.` | a liveness failure: prefix + loop, or `Stuttering` |
| `Action property ... is violated.` | a step broke a `[][...]_v` property — usually a refinement failure |
| `Assumption ... is false.` | an `ASSUME` does not hold for these constants |
| `Successor state is not completely specified` | an action forgot to say what happens to a variable |

## Patterns

| Need | Pattern |
|---|---|
| Is state S reachable? | invariant `~S`; expect a violation (a **witness**) |
| Property about the past | add a **history variable** that records it |
| "Nothing changes for v" | `UNCHANGED v` |
| Any one of several things may happen | `\/` between actions; `\E x \in S : A(x)` |
| A value or "nothing" | add a marker: `S \cup {None}` |
| Timeout | an action with no time guard: may fire whenever waiting |
| Message loss | an action removing the message — with no fairness |
| Crash | reset volatile variables, keep durable ones |
| Bound an unbounded counter | a guard (part of the design) or `CONSTRAINT` (part of the model) |
| Two designs in one spec | a boolean `CONSTANT` and two config files |
| Only steps into safe states | `Next == (A \/ B) /\ Safe'` |
| Sum over a set | a `RECURSIVE` operator with `CHOOSE x \in S : TRUE` |
| L implements H | `H == INSTANCE HighLevel` and `PROPERTY H!Spec` |

## Before you trust a green result

1. How many distinct states? Plausible?
2. A witness for every action and every invariant's *if* part.
3. A mutation that makes each invariant fail.
4. Every fault able to happen at the worst moment.
5. Every fairness condition about infrastructure, and defensible.
6. At least two of everything that can conflict.
