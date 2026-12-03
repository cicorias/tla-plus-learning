# Module 14 — solutions

## 1. The coding agent

[`coding_agent.trellis`](coding_agent.trellis):

```sh
mise run trellis check modules/14-trellis-dsl/solutions/coding_agent.trellis
```

```
tool read_repo      private
tool web_search     untrusted
tool run_tests
tool run_shell      destructive
tool git_push       external destructive idempotent

limit steps 6
limit retries 1
limit calls git_push 1

rule approve @destructive
rule deny @external when tainted
```

One breaking change per requirement:

1. `rule approve run_shell` (forgetting `git_push`): `assert approved
   @destructive` fails — the model proposes a push and it goes straight
   through.
2. `rule deny @external when tainted and private`: `assert never @external
   when tainted` fails; the agent searches the web and pushes without ever
   having read the repo.
3. Remove `idempotent` from `git_push`: a push whose reply is lost is
   retried and happens twice. (Or remove `limit calls git_push 1`: the
   model simply pushes twice.)
4. Remove `limit steps 6`: the model proposes tools for ever.

Note that requirement 2 was stated as "once the agent has read *anything*
from the web" — the blunt policy. Translating English requirements into
assertions faithfully is the hard part; the tool only tells you whether the
rules meet the assertions you wrote.

## 2. Rules versus assertions

1. `assert never @external when tainted and private` and `assert
   terminates` hold. `assert never @external when tainted` fails: the agent
   fetches a page and posts to the pastebin without having read the notes.
   Nothing private leaves — two legs of the trifecta, not three — but an
   attacker's page has just made the agent publish something.
2. It depends on what the outbound tool can do. If posting publicly is
   itself harmful (spam, reputation, a channel for later exfiltration), the
   strict rule; its cost is that the agent cannot both research and publish
   in one run, which may be the product's whole purpose. If only leakage of
   private data matters, the narrower rule. The spec does not choose for
   you; it makes the difference precise.
3. `assert terminates`. Termination comes from the step limit, which is a
   `limit`, not a `rule`.

## 3. Reading the generated TLA+

1. `ToolSucceeds`: `tainted' = (tainted \/ pending \in UntrustedTools)`.
   The context is tainted when the *result* arrives, not when the call is
   allowed — a call that times out puts nothing in the context.
2. Request lost (the tool never ran) versus reply lost (the tool ran and
   the harness never heard). Module 07: silence is ambiguous.
3. Yes — the step is consumed in `Propose`, before the gate. So a model
   that proposes a forbidden tool for ever still runs out of steps.
   Counting only executed calls would let it loop.
4. The ceiling at which `effects[t]` stops increasing: one more than the
   largest `at-most` bound. An assertion `effects[t] <= N` only needs to
   distinguish "N or fewer" from "more than N", so saturating at N + 1
   loses nothing and keeps the counter (and the state space) bounded.
5. `WF_vars(Next)`: the system as a whole keeps moving. It assumes nothing
   about which step the model or the human chooses. Defensible.

## 4. Extending the language

1. In `trellis/trellis.py`:

   ```python
   BUILTIN_LABELS = ("private", "untrusted", "idempotent", "no_retry")
   ```

   and in `generate_tla`, the retry condition of `ToolTimesOut`:

   ```python
   emit("    /\\ IF attempt < MaxRetries /\\ pending \\notin NoRetryTools")
   ```

   Built-in labels always get a set definition (`NoRetryTools`), empty if
   no tool uses the label, so the generated spec parses either way.

2. ```
   agent T
   tool issue_refund destructive no_retry
   limit steps 3
   limit retries 2
   limit calls issue_refund 1
   assert at-most 1 issue_refund
   ```

   Without `no_retry` the assertion fails with the timeout-and-retry trace;
   with it, the assertion holds.

3. With `idempotent`, the harness retries until it gets an answer, so
   (network permitting) the refund happens exactly once *and the agent
   knows*. With `no_retry`, after a timeout the harness gives up: the
   refund happened zero or one times and nobody knows which — the customer
   may be told "something went wrong" after being paid, or never be paid.
   Today's assertions cannot tell them apart, because both satisfy
   `at-most 1`. A candidate: `assert known-outcome <selector>` — whenever
   the harness stops working on a call, it knows whether the effect
   happened. It would hold for `idempotent` (with enough retries... which
   itself needs a fairness assumption about the network — module 06) and
   fail for `no_retry`.

4. `mise run check trellis` reports the generated files as out of date;
   `mise run trellis compile trellis/examples/<file>.trellis` for each
   regenerates them.

## 5. Another language

Open-ended. A good answer notices that the *properties* were the same in
both languages and only the way of writing the system changed.
