# Module 03 — solutions

## 1. Jugs of 5 and 7

Only the constants change (`3` → `5`, `5` → `7`, and the target). The
shortest solution to "6 in the big jug" takes **12 moves** — TLC's trace has
13 states. It is a longer puzzle than it looks; nobody should be expected to
find that by hand, which is rather the point. Because breadth-first search
returns a shortest trace, your answer should have the same length even if
the route differs.

Every target from 1 to 7 is reachable. In general, two jugs can measure any
multiple of the greatest common divisor of their sizes, and gcd(5, 7) = 1.
Try 4 and 6 (gcd 2) and ask for 3: the witness invariant *holds*, which
means the puzzle has no solution.

## 2. River crossing

See [`RiverCrossing.tla`](RiverCrossing.tla) and its two config files:

```sh
mise run tlc solutions/RiverCrossing.cfg          # NothingEaten holds
mise run tlc solutions/RiverCrossing.solve.cfg    # the "error" is the plan
```

1. **Seven crossings**: goat over, back alone, wolf over, goat back, cabbage
   over, back alone, goat over. (TLC may swap the wolf and the cabbage.)
2. With `NothingEaten` only as an invariant, the farmer is *allowed* to make
   unsafe moves, and TLC reports the first one it finds (the farmer crosses
   alone, leaving the wolf with the goat). That is a correct answer to the
   question "can something get eaten?" — yes — but not a crossing plan. To
   get a plan, unsafe moves must be excluded from `Next`.
3. **10** distinct states. There are 16 combinations of four banks; 6 of
   them are unsafe, and all 10 safe ones are reachable.

The pattern `Next == (...) /\ Safe'` is worth remembering. It only works
because each action fully determines the primed variables *before* `Safe'`
is evaluated — conjunct order matters to TLC here.

## 3. Hidden guards

1. `x >= 1` — the result must not be negative.
2. `x < 3` — there must be a value in {1, 2, 3} larger than x.
3. `x /= y` — after the swap the two must differ, so they must differ now.
4. Never enabled. `FALSE` as a conjunct disables the action in every state.
