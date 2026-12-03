# Module 02 homework

## 1. Truth tables by hand (15 min)

Without running anything, say whether each is TRUE or FALSE. Then add them to
[`Playground.tla`](Playground.tla) as `ASSUME` lines (negating the ones you
think are false) and let TLC mark your work.

1. `FALSE => TRUE`
2. `(TRUE => FALSE) => FALSE`
3. `~(TRUE /\ FALSE) <=> (~TRUE \/ ~FALSE)`
4. `\E x \in {} : x = x`
5. `\A x \in 1..3 : \E y \in 1..3 : y > x`
6. `\E y \in 1..3 : \A x \in 1..3 : y >= x`
7. `{} \in {{}}`
8. `{} \subseteq {}`

## 2. Fill in the definitions (60 min)

[`Homework02.tla`](Homework02.tla) contains six definitions marked `TODO` and
a list of `ASSUME` lines that test them. Run it:

```sh
mise run tlc Homework02.tla
```

TLC reports the first `ASSUME` that is false. Replace the `TODO` definitions,
one at a time, until every assumption holds. Do not change the `ASSUME`
lines.

The last one, `MajoritiesOverlap`, is the most important fact in distributed
consensus: *any two majorities of the same group have a member in common*.
You will lean on it in module 09.

## 3. Translate English into TLA+ (30 min)

Let `People` be a set of people, `Age(p)` a person's age and `Friends(p)` the
set of p's friends. Write a formula for each sentence.

1. Everyone is at least 18.
2. Somebody has no friends.
3. Friendship is mutual.
4. Nobody is their own friend.
5. Every adult (18 or over) has at least one friend who is also an adult.
6. There are two different people of the same age.

## Self-check

You are done when you can explain why `\A x \in {} : FALSE` is true, and why
that is dangerous.
