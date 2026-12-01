# Module 01 — solutions

## 1. The trace

```
State 1: ped = "dont_walk", car = "red"     start
State 2: ped = "walk",      car = "red"     pedestrians get "walk"
State 3: ped = "walk",      car = "green"   cars get green WHILE people walk
```

The culprit is the first line of `Next`: cars may go from red to green
whatever the pedestrian signal says.

## 2. A fix

[`Crossing.tla`](Crossing.tla) in this directory adds a condition to that
line:

```tla
\/ car = "red" /\ ped = "dont_walk" /\ car' = "green" /\ ped' = ped
```

Cars may only leave red while nobody is walking. Run it with
`mise run tlc solutions/Crossing.tla`.

Another valid fix is to force `ped' = "dont_walk"` in the same step as the
cars turning green. That also satisfies `Safe`, but it models a signal that
cuts pedestrians off mid-crossing, which is a worse design. The spec can only
tell you whether your property holds, not whether you chose the right
property — a theme that returns in module 10.

## 3. State count

**Four.** With the fix, `ped = "walk"` is only possible while `car = "red"`,
so the reachable states are (red, dont_walk), (red, walk),
(green, dont_walk) and (yellow, dont_walk). The combinations (green, walk)
and (yellow, walk) exist on paper but no behaviour reaches them — which is
precisely what `Safe` says.

The broken version reaches five states before TLC stops at the violation.

## 4. Turnstile

```tla
----------------------------- MODULE Turnstile ------------------------------
VARIABLE state

Init == state = "locked"

Coin == state' = "unlocked"
Push == state' = "locked"

Next == Coin \/ Push

Spec == Init /\ [][Next]_state

TypeOK == state \in {"locked", "unlocked"}
=============================================================================
```

`Coin` has no condition on the current state: from either state, a coin
leads to `unlocked`. That covers "a coin in an unlocked turnstile changes
nothing". TLC finds 2 distinct states.

With a `coins` counter that goes up on every coin while locked, the state
space is infinite — (locked, 0), (unlocked, 1), (locked, 1), (unlocked, 2),
... — and TLC never finishes; it keeps reporting ever more states. TLC can
only check finite state spaces. Module 10 shows the standard remedies
(bounds and state constraints).
