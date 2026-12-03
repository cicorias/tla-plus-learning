# Module 02 — solutions

## 1. Truth values

1. TRUE — a false *if* part makes any implication true.
2. TRUE — the inner implication is FALSE, and `FALSE => FALSE` is TRUE.
3. TRUE — this is De Morgan's law; both sides are TRUE.
4. FALSE — nothing exists in the empty set, whatever the condition.
5. FALSE — for x = 3 there is no larger y in 1..3.
6. TRUE — y = 3 is at least as large as every x.
7. TRUE — `{{}}` is a set with one element, and that element is `{}`.
8. TRUE — every set is a subset of itself; the empty set is a subset of every set.

Compare 5 and 6: swapping `\A` and `\E` changes the meaning. "For every x
there is a y" lets y depend on x. "There is a y for every x" demands one y
that works for all.

## 2. Definitions

See [`Homework02.tla`](Homework02.tla):

```tla
Min(S) == CHOOSE m \in S : \A x \in S : m <= x

Divisors(n) == {d \in 1..n : n % d = 0}

Disjoint(S, T) == S \cap T = {}

Pairs(S) == {P \in SUBSET S : Cardinality(P) = 2}

IsMajority(Q, All) == Q \subseteq All /\ 2 * Cardinality(Q) > Cardinality(All)

MajoritiesOverlap(All) ==
    LET Majorities == {Q \in SUBSET All : IsMajority(Q, All)}
    IN  \A Q1, Q2 \in Majorities : Q1 \cap Q2 /= {}
```

Notes:

- `Min` uses `CHOOSE` legitimately: the minimum is unique.
- `IsMajority` writes "more than half" as `2 * |Q| > |All|` to avoid
  division, which rounds.
- `\A Q1, Q2 \in Majorities` is shorthand for two nested quantifiers.
- Why majorities overlap: two disjoint sets that each hold more than half
  the members would together hold more than all of them.

## 3. Translations

```tla
1. \A p \in People : Age(p) >= 18
2. \E p \in People : Friends(p) = {}
3. \A p, q \in People : q \in Friends(p) => p \in Friends(q)
4. \A p \in People : p \notin Friends(p)
5. \A p \in People : Age(p) >= 18 => \E q \in Friends(p) : Age(q) >= 18
6. \E p, q \in People : p /= q /\ Age(p) = Age(q)
```

Number 5 shows the standard pairing: "every A that is B ..." becomes
`\A ... : B => ...` (implication), while "some A that is B ..." becomes
`\E ... : B /\ ...` (conjunction). Using `/\` under `\A`, or `=>` under `\E`,
is almost always a mistake.
