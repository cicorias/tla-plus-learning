# Module 01 homework

Solutions are in [`solutions/`](solutions/README.md). Try first.

## 1. Read a trace (15 min)

[`Crossing.tla`](Crossing.tla) models a road crossing with two signals: `car`
(red/green/yellow) and `ped` (walk/dont_walk). It claims the invariant

```tla
Safe == ped = "walk" => car = "red"
```

(`=>` is "implies": *if* pedestrians may walk *then* the cars have red.)

Run it:

```sh
mise run tlc Crossing.tla
```

1. Write down the trace TLC prints, in plain English, one line per state.
2. Which line of `Next` is the culprit?

## 2. Fix it (20 min)

Change `Next` so that `Safe` holds. Re-run until TLC reports no error.
There is more than one reasonable fix; choose one and write a sentence saying
why you chose it.

## 3. Count the states (10 min)

Before running your fixed spec: how many distinct states do you expect TLC to
find? (There are 3 × 2 = 6 combinations of values. Are all of them
reachable?) Then check your answer against TLC's `distinct states found`.

## 4. Write one from scratch (30 min)

Write `Turnstile.tla`: a subway turnstile that is either `"locked"` or
`"unlocked"`. Inserting a coin unlocks it; pushing through locks it again.
Pushing a locked turnstile and inserting a coin into an unlocked one are
allowed and change nothing.

- Start from a copy of `TrafficLight.tla`. Remember the module name must
  match the file name.
- Write `Turnstile.cfg` checking a `TypeOK` invariant.
- Then add a variable `coins` that counts coins inserted while locked. What
  happens when you run TLC? Why? (You will fix this properly in module 10;
  for now, just explain it.)

## Self-check

You are done when you can explain, without notes, the difference between
`light = "red"`, `light' = "red"` and `Colors == {...}`.
