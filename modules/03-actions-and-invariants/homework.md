# Module 03 homework

## 1. A different puzzle (15 min)

Copy `DieHard.tla` and change the jugs to 5 and 7 gallons, with a target of
6 in the big jug. (Remember the module name must match the file name, and
`TypeOK` needs updating.) How many moves does the shortest solution take?
Is there a target between 1 and 7 that cannot be reached?

## 2. The river crossing (90 min)

A farmer has to take a wolf, a goat and a cabbage across a river. The boat
holds the farmer and at most one passenger. If the farmer is not there, the
wolf eats the goat, and the goat eats the cabbage.

Write `RiverCrossing.tla` and have TLC find the crossing plan.

Suggested design:

- Four variables — `farmer`, `wolf`, `goat`, `cabbage` — each `"left"` or
  `"right"`.
- A helper `Other(bank)` giving the opposite bank.
- Four actions: `CrossAlone`, `TakeWolf`, `TakeGoat`, `TakeCabbage`. The
  "take" actions need a guard: the passenger must be on the farmer's bank.
- A formula `NothingEaten` describing the safe states.
- The farmer never makes an unsafe move. There are two ways to model that;
  try both and compare what TLC tells you:
  1. Check `NothingEaten` as an **invariant**. (What is the trace?)
  2. Make safety part of the **step**: `Next == (CrossAlone \/ ...) /\ NothingEaten'`.
     A primed formula is evaluated in the next state.
- A deliberately false invariant `NotSolved`, and a config that checks it.

Questions:

1. How many crossings does the solution need?
2. With approach 1, why is TLC's trace not useful as a plan?
3. With approach 2, how many distinct states are reachable?

## 3. Guards (20 min)

For each action, give the guard hidden inside it — the condition on the
*current* state under which the action is enabled. `x` and `y` are natural
numbers.

1. `x' = x - 1 /\ x' >= 0`
2. `x' \in {1, 2, 3} /\ x' > x`
3. `x' = y /\ y' = x /\ x' /= y'`
4. `x' = x + 1 /\ FALSE`

## Self-check

Explain to an imaginary colleague why `Spec == Init /\ [][Next]_vars` cannot
guarantee that the Die Hard heroes ever solve the puzzle.
