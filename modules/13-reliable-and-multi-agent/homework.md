# Module 13 homework

## 1. Durable execution (45 min)

Work on a copy of `DurableAgent.tla`.

1. Swap the order: write the log **before** calling the tool (and drop the
   idempotency key). Which invariant fails? Narrate the trace as a customer
   would experience it.
2. Restore the original order. Now model a key that is generated freshly on
   each attempt: after a `Crash`, the tool has not seen the "new" key.
   (Simplest: `Crash` sets `keySeen' = FALSE`.) What happens, and what
   real-world coding mistake does this represent?
3. Extend the workflow to **two** steps in sequence (refund, then send a
   confirmation email), each with its own log entry and key. State and
   check: at most one refund, at most one email, and no email is ever sent
   unless the refund has happened.

## 2. Handoffs (45 min)

1. In `Handoff.cfg`, set `MaxHandoffs = 0`. Does `EventuallyDone` hold?
   What kind of system is this?
2. Add an action `Escalate` — when the handoff budget is spent, the task
   goes to a human queue (`owner' = "human"`) and a human completes it.
   Humans are not in `Agents`. Which fairness assumption do you now need,
   and can you defend it?
3. Write down, in one sentence each, what `Handoff.cfg`,
   `Handoff.nolimit.cfg` and `Handoff.wishful.cfg` each *assume* and each
   *conclude*. Which of the three would you be willing to put in a design
   review?

## 3. Shared workspace (90 min)

[`SharedWorkspace.tla`](SharedWorkspace.tla):

```sh
mise run tlc SharedWorkspace.tla
```

1. Explain the trace with reference to module 05.
2. Fix it with **optimistic concurrency**: a write succeeds only if the
   file's version is still the one the agent read; otherwise the agent
   discards its snapshot and reads again. The spec already tracks `version`
   and `readVersion`.
3. Check `NoLostEdits` and `EventuallyAllDone`. For the liveness property,
   decide what fairness you need and argue that it is defensible.
4. Why does the retry loop terminate here? Would it still terminate if
   agents kept making *new* edits for ever? What does a real system add to
   cope?
5. In your fix, the version check and the write are one atomic action.
   What must the storage layer provide for that to be true? What happens to
   `NoLostEdits` if you split them into two actions?

## 4. Find the wishful assumption (30 min)

Here are four fairness conditions from imaginary agent specs. For each,
say whether it is defensible, and if not, what harness mechanism would
replace it.

1. `WF_vars(ToolReturns)`
2. `SF_vars(ModelChoosesCheapTool)`
3. `WF_vars(HumanReviews)`
4. `\A a \in Agents : WF_vars(AgentAcceptsTask(a))`

## Self-check

State the "Rule for Part III" about fairness from memory, and give one
example on each side of the line.
