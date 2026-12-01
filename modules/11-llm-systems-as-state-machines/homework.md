# Module 11 homework

## 1. Mutate the harness (30 min)

In a copy of `AgentLoop.tla`, make each change, predict which property
breaks, and run TLC.

1. `HarnessRuns` drops the guard `request \in Allowed`.
2. `ModelRequestsTool` is restricted to `\E t \in Allowed`, **and** the
   guard in `HarnessRuns` is dropped. Does `OnlyAllowedToolsRun` hold? Is
   the system safe? What does this tell you about where to put assumptions?
3. `HarnessRejects` no longer exists (delete it from `Next`).
4. Steps are counted in `HarnessRuns` instead of `ModelRequestsTool` — a
   budget on *executed* calls rather than *requested* ones.

For number 4, explain the counterexample in a sentence a product manager
would understand.

## 2. A spending limit (60 min)

[`CostBudget.tla`](CostBudget.tla): each tool call costs money (`search`
costs 1, `deep_research` costs 3), and the harness is supposed to keep
total spend within `Budget`.

```sh
mise run tlc CostBudget.tla
```

1. Explain the trace. What is the harness actually checking, and what
   should it check?
2. Fix it. Both `WithinBudget` and `Terminates` must hold.
3. After your fix, can the run end with money left over that is too little
   to buy anything? Is that a bug? How does your `HarnessStops` deal with
   it?
4. Real costs are known only *after* a call returns (tokens used). Sketch
   how the model changes if the harness knows only an upper bound on each
   call's cost beforehand. Which invariant would you check?

## 3. Parallel tool calls (60 min, stretch)

Many harnesses let the model request several tool calls in one turn and run
them concurrently. Extend `AgentLoop.tla`:

- the model requests a non-empty **set** of tools;
- the harness filters it against `Allowed`;
- the allowed calls run concurrently and return in any order;
- the model thinks again only when all have returned.

Check the three original properties, plus a new one: the model is never
asked to think while a tool call is still running. How much does the state
space grow with two parallel calls? With three?

## 4. Write the dictionary for a system you know (30 min)

Take an LLM application you have used or built. List its actors, the
messages between them, the state each holds, and what can fail. Then write
three properties in English — one "never", one "at most", one "eventually"
— and say which component would have to enforce each.

Keep this; it is the seed of your capstone (module 16).

## Self-check

Explain to a sceptical colleague why "we told the model not to" is not a
safety property, in under a minute.
