# Module 14 homework

## 1. Specify an agent (45 min)

Write `coding_agent.trellis` for this system.

> A coding agent can read the company's source repository, search the web
> for documentation, run the test suite in a sandbox, run arbitrary shell
> commands on the developer's machine, and push commits to the remote.
> Pushing is safe to retry. The agent must stop after 6 steps, calls may be
> retried once, and it may push at most once per run.

Requirements:

1. A human sees every shell command and every push before it runs.
2. Once the agent has read anything from the web, nothing leaves the
   machine.
3. At most one push happens per run.
4. Every run ends.

Label the tools, write the rules, write the assertions, and get all of
them to pass. Then, for each requirement, find **one** change to a rule,
limit or label that makes its assertion fail, and read the counterexample.

## 2. Rules versus assertions (20 min)

In `trellis/examples/research_bot.trellis`:

1. Replace `rule deny @external when tainted` with
   `rule deny @external when tainted and private`. Which assertions hold
   now? Explain the one that fails in terms of the trifecta.
2. Which of the two rules would you deploy, and what does the stricter one
   cost the user?
3. Delete every `rule` line and keep `limit steps 4`. Which assertion still
   holds, and why?

## 3. Read the generated TLA+ (40 min)

Compile `refund_bot.trellis` and answer from the `.tla` file.

1. Which action sets `tainted`? Why there and not in `Allow`?
2. `ToolTimesOut` contains `DoWork \/ UNCHANGED <<applied, effects, log>>`.
   What real-world ambiguity do the two branches represent?
3. `Block` is enabled when `Denied(pending) \/ OverLimit(pending)`. Does a
   blocked proposal consume a step? Why does that matter for
   `assert terminates`? (Module 11, homework 1.4.)
4. What is `EffectCap`, and why is the model still sound with it?
5. Find the fairness condition. Is it defensible by module 13's rule?

## 4. Extend the language (90 min)

Add a built-in label **`no_retry`**: the harness never retries a tool
carrying it, whatever `limit retries` says. (At-most-once delivery, as an
alternative to idempotency.)

1. Make the change in `trellis/trellis.py`. It needs two edits: the set of
   built-in labels, and one line of the generated `ToolTimesOut`.
2. Write a Trellis file where `assert at-most 1 issue_refund` fails with a
   plain destructive tool, and passes when the tool is labelled `no_retry`.
3. `no_retry` and `idempotent` both make that assertion pass. What is the
   difference for the customer? Is there an assertion in today's Trellis
   that could tell the two apart? Propose one (name and meaning; you need
   not implement it).
4. Run `mise run check trellis` to make sure the existing examples still
   pass and the committed generated files are flagged as out of date (they
   now have one more definition). Regenerate them.

## 5. Stretch: another language (open-ended)

Pick Quint, P, FizzBee or Alloy. Install it, and model `AgentLoop` from
module 11 with the allowlist and budget properties. Write half a page:
what was easier than TLA+, what was harder, and who on your team you would
give it to.

## Self-check

Give one question about an agent system that Trellis answers well, and one
it cannot express at all.
