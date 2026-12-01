# Module 11 — solutions

## 1. Mutations

1. `OnlyAllowedToolsRun` fails in three steps: the model requests
   `delete_file` and the harness runs it.
2. `OnlyAllowedToolsRun` **holds** — and the system is not safe. The
   property now holds because the *spec* assumes the model only asks for
   allowed tools, not because the harness checks. A real model is under no
   such obligation. Assumptions about the model belong in a short, explicit
   list; never let one slip in by narrowing a quantifier.
3. The model requests a disallowed tool and then **no action is enabled**:
   the run is stuck in `checking`. With the shipped config (deadlock
   checking is off, because `done` and `stopped` are meant to be final) TLC
   reports this as a liveness failure — `Terminates` is violated by a trace
   that ends in stuttering. Remove `CHECK_DEADLOCK FALSE` and it is
   reported as a deadlock instead. Either way this is the hung agent: an
   unhandled case in the harness. Every request needs an answer, including
   "no".
4. `Terminates` fails. The model can request a *disallowed* tool for ever;
   each request is rejected, never executed, never counted. "We limited the
   agent to 4 tool calls, and it made a million tool requests that we
   refused, one at a time, at our expense." Budget the thing that costs you
   (model turns), not the thing you hoped it would spend them on.

## 2. Spending limit

1. The harness checks `spent < Budget` — "is there any money left?" — and
   then spends `Cost[t]`, which may be more than what is left. With
   `Budget = 5`: four searches (spent 4), then `deep_research` (spent 7).
   A classic boundary bug: the check and the charge are about different
   quantities.
2. [`CostBudget.tla`](CostBudget.tla):

   ```tla
   ModelCallsTool(t) ==
       /\ phase = "thinking"
       /\ spent + Cost[t] <= Budget
       ...

   HarnessStops ==
       /\ phase = "thinking"
       /\ \A t \in Tools : spent + Cost[t] > Budget
       ...
   ```

3. Yes: with `Budget = 5` the run can stop at `spent = 5`, or the model can
   finish early at any amount. It can never be stuck with unspendable
   change, because the cheapest tool costs 1; if the cheapest cost 2 you
   could be left with 1. That is why `HarnessStops` is "nothing is
   affordable" and not `spent >= Budget` — with the old guard and a
   cheapest cost of 2, the agent at `spent = Budget - 1` could neither call
   a tool nor be stopped, and `Terminates` would rest entirely on the model
   choosing to finish.
4. Reserve the upper bound before the call and settle afterwards:
   `reserved' = reserved + MaxCost[t]` on request; on return, pick the
   actual cost nondeterministically in `1..MaxCost[t]`, add it to `spent`
   and release the reservation. The invariant is
   `spent + reserved <= Budget`. Checking only `spent <= Budget` would miss
   overspend by calls that are in flight — which matters as soon as calls
   run in parallel (exercise 3).

## 3. Parallel calls (sketch)

Replace `request` by `requested \in SUBSET Tools`, add
`running \in SUBSET Tools`, and split the tool step into one `ToolReturns(t)`
per running call:

```tla
ModelRequestsTools(S) ==
    /\ phase = "thinking" /\ BudgetLeft /\ S /= {}
    /\ requested' = S /\ phase' = "checking" /\ ...

HarnessDispatches ==
    /\ phase = "checking"
    /\ running' = requested \cap Allowed
    /\ executed' = executed \cup (requested \cap Allowed)
    /\ phase' = IF requested \cap Allowed = {} THEN "thinking" ELSE "running"
    /\ ...

ToolReturns(t) ==
    /\ phase = "running" /\ t \in running
    /\ running' = running \ {t}
    /\ phase' = IF running = {t} THEN "thinking" ELSE "running"
    /\ ...

NoThinkingWhileRunning == phase = "thinking" => running = {}
```

The state space grows with the number of subsets of `Tools` that can be in
flight, and with the orders in which they return — but since `running` is a
set, the *order* of returns does not multiply states the way a sequence
would (module 04's advice).

## 4. Dictionary

Answers vary. A good answer names at least one property that, on
reflection, is currently enforced only by the system prompt.
