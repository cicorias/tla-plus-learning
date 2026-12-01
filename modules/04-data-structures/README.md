# Module 04 — Data structures

> **Part I** · about 3 hours · prerequisite: [module 03](../03-actions-and-invariants/README.md)

## Overview

Real systems have accounts, queues, messages and tables, not single numbers.
TLA+ offers three structures for modelling them — **functions**, **records**
and **sequences** — and they are all the same thing underneath. This module
also introduces **constants**, which let one spec be checked at several
sizes.

## You will learn

- Functions: TLA+'s arrays, maps and dictionaries
- `EXCEPT`: how to say "the same function, with one entry different"
- Records and sequences, and the `Sequences` module
- `CONSTANTS`, and how a config file turns a spec into a *model*
- How to write a `TypeOK` invariant for structured state

## Functions

A **function** maps each element of a set (its **domain**) to a value. It is
what programmers call a map or dictionary; mathematicians got there first.

```tla
balance == [a \in {"alice", "bob"} |-> 10]     \* everyone has 10
balance["alice"]                                \* application: 10
DOMAIN balance                                  \* {"alice", "bob"}
[{"alice", "bob"} -> 0..3]                      \* the SET of all functions
                                                \* from those accounts to 0..3
```

Note the two arrows. `|->` builds *one* function. `->` builds the *set of
all* functions between two sets, and is what you use in type invariants:

```tla
TypeOK == balance \in [Accounts -> Int]
```

### EXCEPT

State changes one entry at a time, but an action must describe the *whole*
next value of a variable. `EXCEPT` builds a function that is the same as
another except where stated:

```tla
balance' = [balance EXCEPT !["alice"] = 7]
balance' = [balance EXCEPT ![from] = @ - amount,
                           ![to]   = @ + amount]
```

Inside `EXCEPT`, `@` means "the old value at this position".

The beginner's mistake is `balance'[from] = balance[from] - amount`. That
says something about one entry of `balance'` and nothing about the others —
or even that `balance'` is a function — and TLC rejects it.

## The bank

Open [`Bank.tla`](Bank.tla).

```tla
CONSTANTS Accounts, StartBalance, MaxTransfer, CheckFunds

VARIABLE balance

Init == balance = [a \in Accounts |-> StartBalance]

Transfer(from, to, amount) ==
    /\ from /= to
    /\ CheckFunds => amount <= balance[from]
    /\ balance' = [balance EXCEPT ![from] = @ - amount,
                                  ![to]   = @ + amount]

Next == \E from, to \in Accounts, amount \in 1..MaxTransfer :
            Transfer(from, to, amount)
```

Three things are new.

**Constants.** A `CONSTANT` is a value fixed for the whole behaviour but not
fixed by the spec. The spec works for *any* set of accounts; the config file
picks one:

```
CONSTANTS
    Accounts = {"alice", "bob", "carol"}
    StartBalance = 3
    MaxTransfer = 2
    CheckFunds = TRUE
```

A spec plus a choice of constants and properties is called a **model**. One
spec, many models: `Bank.cfg` and `Bank.nocheck.cfg` differ in one line.

**Parameterised actions.** `Transfer(from, to, amount)` is an action with
parameters, and `Next` says "for *some* choice of parameters, that action
happens". `\E` in `Next` is how TLC is told to try every account pair and
every amount.

**A flag for a design decision.** `CheckFunds => amount <= balance[from]`
is a guard that only applies when `CheckFunds` is TRUE. This course often
puts the buggy and the fixed design in one spec behind a boolean constant,
so that you can see both outcomes without two nearly identical files.

Run both models:

```sh
cd modules/04-data-structures
mise run tlc Bank.cfg
mise run tlc Bank.nocheck.cfg
```

The second fails `NoOverdraft` after a short trace. The first also checks:

```tla
MoneyConserved == Sum(balance, Accounts) = StartBalance * Cardinality(Accounts)
```

`Sum` is defined recursively — TLA+ has no loops:

```tla
RECURSIVE Sum(_, _)
Sum(f, S) ==
    IF S = {} THEN 0
    ELSE LET x == CHOOSE y \in S : TRUE
         IN  f[x] + Sum(f, S \ {x})
```

Pick any element (`CHOOSE y \in S : TRUE` — we do not care which), add its
value, recurse on the rest.

## Records

A **record** is a function whose domain is a set of field names, with
friendlier syntax:

```tla
msg == [id |-> 7, kind |-> "refund"]       \* one record
msg.kind                                    \* "refund"   (same as msg["kind"])
[msg EXCEPT !.kind = "order"]               \* a changed copy
[id : 1..4, kind : {"order", "refund"}]     \* the SET of all such records
```

Again two notations: `|->` for one record, `:` for the set of records.

## Sequences

A **sequence** (or **tuple**) is a function whose domain is `1..n`. Indexing
starts at **1**.

```tla
s == <<"a", "b", "c">>
s[1]                    \* "a"
Len(s)                  \* 3
Head(s)                 \* "a"
Tail(s)                 \* <<"b", "c">>
Append(s, "d")          \* <<"a", "b", "c", "d">>
s \o <<"x", "y">>       \* concatenation
Seq(S)                  \* the set of all finite sequences over S
```

These come from `EXTENDS Sequences`.

[`MessageQueue.tla`](MessageQueue.tla) uses a sequence of records as a FIFO
queue:

```tla
Send(kind) ==
    /\ nextId <= MaxMessages
    /\ Len(queue) < Capacity
    /\ queue' = Append(queue, [id |-> nextId, kind |-> kind])
    /\ nextId' = nextId + 1
    /\ UNCHANGED received

Receive ==
    /\ queue /= <<>>
    /\ received' = Append(received, Head(queue).id)
    /\ queue' = Tail(queue)
    /\ UNCHANGED nextId
```

and checks three invariants. Read them and say each in English before
running:

```tla
Bounded     == Len(queue) <= Capacity
InOrder     == \A i \in 1..Len(received) : received[i] = i
NothingLost == Len(queue) + Len(received) = nextId - 1
```

```sh
mise run tlc MessageQueue.tla
```

Note `received`: the system does not need it, the *property* does. A
variable that exists only to record history so that a property can talk
about it is called a **history variable**. You will use them often.

## Choosing a structure

| You are modelling | Use |
|---|---|
| "each X has a Y" (per-process state, balances, votes) | function `[X -> Y]` |
| a thing with named parts (a message, a request) | record |
| order matters (a log, a FIFO queue) | sequence |
| order does not matter, no duplicates (who has voted, messages sent) | set |

Prefer sets when you can: `{a, b}` and `{b, a}` are one state, whereas
`<<a, b>>` and `<<b, a>>` are two. Fewer states means faster checking.

## Checkpoints

<details><summary>What is <code>[x \in 1..3 |-> x * x][2]</code>?</summary>

4. The function maps 1→1, 2→4, 3→9; applying it to 2 gives 4.

</details>

<details><summary>How many elements does <code>[{"a", "b"} -> {0, 1, 2}]</code> have?</summary>

9: each of the 2 domain elements can map to any of 3 values, 3² = 9.

</details>

<details><summary>In Bank.nocheck.cfg, why does TLC stop even though negative balances are unbounded?</summary>

TLC stops at the first invariant violation it meets, and breadth-first search
meets one after very few steps. If no invariant caught it, the state space
would be infinite and TLC would run until it exhausted memory or patience.

</details>

<details><summary>Is <code>&lt;&lt;1, 2&gt;&gt; = [i \in 1..2 |-> i]</code>?</summary>

TRUE. A sequence *is* a function with domain 1..n. Likewise a record is a
function with a domain of strings.

</details>

## Key takeaways

- Functions, records and sequences are one concept with three syntaxes.
- `|->` builds one value; `->` and `:` build the *set* of all such values,
  for type invariants.
- Change one entry with `[f EXCEPT ![k] = ...]`; `@` is the old value.
- Constants make a spec reusable; a config file fixes them to make a model.
- Sequences start at 1.

**Next:** [homework](homework.md), [quiz](quiz.md), then
[module 05](../05-concurrency-and-pluscal/README.md).
