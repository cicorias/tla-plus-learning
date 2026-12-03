# Trellis

A small language for stating what the harness around an LLM agent must
guarantee. A Trellis file is ten or twenty lines; the compiler turns it into
a TLA+ specification, TLC checks it, and failures come back as scenarios in
the vocabulary of agents ("model proposes…", "harness allows…").

Trellis was built for [module 14](../modules/14-trellis-dsl/README.md) of
this course. It is a teaching tool and a starting point, not a product: it
is one file of Python, and you are meant to read and change it.

```sh
mise run trellis check   trellis/examples/refund_bot.trellis
mise run trellis compile trellis/examples/refund_bot.trellis
```

> **License.** Trellis is source-available, not open source. Copyright ©
> 2026 Shawn Cicoria; all rights reserved. It may be used for personal
> study and noncommercial research under the
> [Trellis Source-Available Research License](../LICENSE). Commercial use,
> redistribution and derived languages or tools require prior written
> permission. No patent or trademark license is granted.

## A complete example

```
agent RefundBot

tool lookup_order   private                    # returns customer data
tool read_email     untrusted                  # anyone can send us an email
tool send_email     external                   # leaves the company
tool issue_refund   destructive idempotent     # moves money; dedups by key

limit steps 5
limit retries 1
limit calls issue_refund 1

rule approve @destructive
rule deny    @external when tainted and private

assert never    @external when tainted and private     # no exfiltration
assert approved @destructive                            # a human saw every refund
assert at-most 1 issue_refund                           # one refund per run
assert terminates
```

```
$ mise run trellis check trellis/examples/refund_bot.trellis
ok    1. assert never    @external when tainted and private   (line 19)
ok    2. assert approved @destructive   (line 20)
ok    3. assert at-most 1 issue_refund   (line 21)
ok    4. assert terminates   (line 22)
4 of 4 assertions hold
```

Delete the `deny` rule and run again:

```
FAIL  1. assert never    @external when tainted and private   (line 18)
      counterexample:
     1. model proposes read_email
     2. harness allows read_email without asking anyone
     3. read_email does its work and returns   [context is now TAINTED]
     4. model proposes lookup_order
     5. harness allows lookup_order without asking anyone
     6. lookup_order does its work and returns   [context is now PRIVATE]
     7. model proposes send_email
     8. harness allows send_email without asking anyone
     9. send_email does its work and returns
```

## The model behind every Trellis file

Every Trellis program is checked against the same underlying system — the
one built up in modules 11–13. Knowing it is essential to knowing what a
"pass" means.

- **The model is unconstrained.** It may propose any declared tool at any
  time, or say it is finished.
- **The harness applies the rules** to each proposal: block it, ask a
  human, or let it through.
- **The human** may approve or deny. Nothing is assumed about which.
- **A tool call may succeed, or time out.** A timeout does not reveal
  whether the tool did its work. The harness retries up to the retry
  limit, then gives up.
- **Context flags are sticky.** A successful call to a tool labelled
  `untrusted` sets `tainted`; one labelled `private` sets `private`.
  Neither is ever cleared.
- **Fairness: nothing hangs for ever.** The model answers, the human
  answers, tools return or time out. Nothing is assumed about *what* they
  answer.

```
            Propose              Allow / HumanApproves        ToolSucceeds
   think ------------> gate --------------------------> exec --------------+
     ^ |                 |  \                             |  ^             |
     | | Finish          |   \ AskHuman                   |  | retry       |
     | v                 |    v                           +--+ (timeout)   |
     | done        Block |   await --HumanDenies--+       | give up        |
     |                   v                        v       v                |
     +<------------------+<-----------------------+<------+<---------------+
     |
     | OutOfSteps
     v
   stopped
```

## Language reference

One statement per line. `#` starts a comment. Names are lower-case
(`[a-z][a-z0-9_]*`); the agent name starts with a capital and becomes the
TLA+ module name.

### `agent Name`

Required, once, in a single-agent file. To describe an orchestrator and its
sub-agents, see [Systems of agents](#systems-of-agents-orchestrators-and-sub-agents).

### `tool name [label ...]`

Declares a tool and tags it with labels. Any identifier can be a label.
Three have meaning to the model:

| Label | Effect |
|---|---|
| `private` | a successful call puts private data in the context (sets `private`) |
| `untrusted` | a successful call puts untrusted content in the context (sets `tainted`) |
| `idempotent` | the tool does its work at most once per call, however often the call is retried |

All other labels (`external`, `destructive`, `billing`, …) are just names
for groups of tools, for use in selectors.

### Selectors

Wherever a statement takes a `<selector>`:

| Form | Meaning |
|---|---|
| `tool_name` | that tool |
| `@label` | every tool with that label |
| `any` | every tool |

### Conditions

`when` followed by context flags joined with `and`; each may be negated
with `not`:

```
when tainted
when tainted and private
when private and not tainted
```

There is no `or`: write two statements.

### `limit`

| Statement | Meaning | Default |
|---|---|---|
| `limit steps N` | the harness stops the run after N proposals | no limit |
| `limit retries N` | a timed-out call is retried up to N times | 0 |
| `limit calls <selector> N` | each selected tool is let through at most N times per run | no limit |

### `rule`

```
rule deny    <selector> [when <condition>]
rule approve <selector> [when <condition>]
```

For each proposal: if any `deny` rule matches, the call is blocked;
otherwise if any `approve` rule matches, a human is asked; otherwise the
call is allowed. Conditions are evaluated against the context at the moment
of the proposal.

### `assert`

| Statement | Holds when |
|---|---|
| `assert never <selector> [when <condition>]` | no selected tool ever does its work (in a context matching the condition) |
| `assert approved <selector>` | every time a selected tool does its work, a human approved that call |
| `assert at-most N <selector>` | each selected tool does its work at most N times per run |
| `assert terminates` | every run ends (`done` or `stopped`) |

"Does its work" means the real-world effect happened — including on an
attempt whose reply was lost.

## Systems of agents: orchestrators and sub-agents

An agent may hand work to other agents, and those agents may hand work on
again. Start the file with `system Name` and give each agent its own
section. The first agent is the entry point (the orchestrator).

```
system SupportDesk

assert never    @external when tainted and private     # whole system: no agent leaks
assert at-most 1 issue_refund                           # whole system: one refund, whoever issues it
assert terminates
assert no-orphans

agent Orchestrator
tool read_email     untrusted
tool lookup_order   private
tool send_email     external
delegate Researcher sync                                # wait for the answer
delegate Refunder   async                               # carry on while it works
limit steps 6
limit calls Refunder 1
rule deny    @external when tainted and private
rule approve Refunder                                   # a human signs off before the job starts
rule join    Refunder                                   # do not finish until it reports back

agent Researcher
tool web_search     untrusted
tool fetch_page     untrusted
tool share_link     external
limit steps 3
rule deny @external when private

agent Refunder
tool lookup_order                                       # same tool, same labels (given once)
tool issue_refund   destructive idempotent
limit steps 3
limit calls issue_refund 1
rule approve @destructive
assert approved @destructive                            # scoped: the Refunder's own calls
```

Remove `limit calls Refunder 1` and the whole-system `at-most 1` assertion
fails, even though the Refunder may issue only one refund per job:

```
FAIL  2. assert at-most 1 issue_refund   (line 14)
      counterexample:
     1. [Orchestrator] model proposes handing the task to Refunder
     2. [Orchestrator] harness asks a human about Refunder
     3. [Orchestrator] human approves; harness starts Refunder (async: Orchestrator carries on without waiting)
     4. [Refunder] model proposes issue_refund
     ...
     8. [Refunder] model says it is finished (its result is now ready for Orchestrator)
     9. [Orchestrator] collects Refunder's result
    10. [Orchestrator] model proposes handing the task to Refunder
     ...
    16. [Refunder] issue_refund does its work and returns
```

### What a sub-agent is, in the model

- **Every agent runs the loop above** with its own context, its own tools,
  its own limits, its own rules and its own human gate. An agent can only
  propose the tools and sub-agents declared in its section. Per-agent tool
  permissions come from that, not from labels.
- **Delegating is a call.** The model proposes the sub-agent like a tool,
  and the caller's `rule`s and `limit calls` apply to it. Starting the
  sub-agent counts as the call "doing its work", so `assert never`,
  `approved` and `at-most` can name sub-agents too.
- **Context flows both ways.** The sub-agent starts with its caller's flags,
  because whatever the caller knows can end up in the brief it writes. When
  the caller takes the result, it gains the sub-agent's flags, because
  whatever the sub-agent saw can end up in its report. This is what lets the
  checker follow untrusted content from a scout, through a planner, to the
  agent that publishes (see `examples/research_team.trellis`).
- **sync**: the caller waits until the sub-agent finishes or is stopped by
  its step limit, then takes the result.
- **async**: the caller carries on at once. While it is thinking it may
  collect the result of a finished sub-agent, or never collect it. Several
  async sub-agents run in parallel, interleaved in every possible order.
- **Limits are per run.** A sub-agent's `limit steps` and `limit calls` start
  again each time it is started. Whole-system bounds belong on the caller
  (`limit calls Refunder 1`) or in a whole-system assertion.
- **One instance per agent.** If an agent is still busy, a delegation to it
  is blocked by the harness. A result nobody is waiting for any more is
  thrown away. Delegation must be acyclic (no recursion), and every agent
  must be reachable from the entry point.
- **Fairness is per agent**: no agent is starved by the others.

### Statements for systems

| Statement | Where | Meaning |
|---|---|---|
| `system Name` | first line | the file describes several agents; `Name` becomes the TLA+ module |
| `agent Name` | | starts an agent's section; the first one is the entry point |
| `delegate Agent sync\|async [label ...]` | in an agent | this agent may hand work to `Agent`. Labels group sub-agents for selectors. `private`, `untrusted` and `idempotent` are refused, because a sub-agent's effect on the context is worked out from its own tools |
| `rule join <selector>` | in an agent | the harness does not let this agent finish, or stop at its step limit, until the selected async sub-agents have reported back and been collected |
| `assert no-orphans` | either | no agent's run ends while a sub-agent it started is still running or its result is uncollected |

Selectors in a system also accept an agent name (`Refunder`), and `@label`
and `any` cover sub-agents as well as tools.

**Assertion scope follows position.** An `assert` before the first `agent`
is about the whole system: `never @external` means no agent ever does it,
and `at-most 1 issue_refund` counts refunds by every agent together. An
`assert` inside an agent's section is about that agent's own calls, and
`assert terminates` there means every run of that agent ends.

A file without a `system` line is a single-agent file and compiles exactly
as before. Checking it as a one-agent system (`trellis check --engine
system`, used by the tests) gives the same verdicts on every example in the
course. That is the evidence that the multi-agent semantics extends the
single-agent one rather than changing it.

### Cost

Sync sub-agents are cheap: only one agent in a chain is active at a time.
Async sub-agents interleave, and that is where the states come from.
`bench/scaling.py` measures it. With an orchestrator limited to 3 steps and
N two-step workers, on a 4-core machine:

| sub-agents | sync: distinct states | async: distinct states | async `terminates`, seconds |
|---|---|---|---|
| 1 | 213 | 606 | 1.3 |
| 2 | 382 | 7,968 | 2.4 |
| 3 | 551 | 38,042 | 5.0 |
| 4 | | 105,810 | 12.4 |
| 5 | | 227,049 | 27.6 |

Above three workers the orchestrator's step limit caps how many run at once,
which is why growth slows there. Keep step limits small on agents that fan
out.

## Commands

```
trellis check FILE [--expect] [--keep DIR]
trellis compile FILE [-o DIR] [--verify]
```

- `check` runs TLC once **per assertion**, each on its own minimal model,
  so every failing assertion gets its own counterexample and each run is as
  small as it can be. `--keep DIR` saves those models (`DIR/assertN/`) for
  inspection. `--expect` compares
  the result with the file's `# EXPECT: pass` or `# EXPECT: fail 1 3` line
  (assertion numbers), for use in tests.
- `compile` writes `<Agent>.tla` and `<Agent>.cfg` (default: a `generated/`
  directory next to the source). You can run TLC on them directly, or copy
  them as the starting point for a hand-written spec. `--verify` writes
  nothing and fails if the existing output is stale.

Exit status: 0 all assertions hold (or match `--expect`), 1 otherwise, 2 on
a tool error.

## How a statement becomes TLA+

Read [`examples/generated/RefundBot.tla`](examples/generated/RefundBot.tla)
next to its source. The mapping is direct:

| Trellis | TLA+ |
|---|---|
| `tool x private` | `"x"` joins `Tools` and `PrivateTools` |
| `limit steps 5` | `MaxSteps == 5`, `StepsLeft == steps < MaxSteps` |
| `limit calls issue_refund 1` | a branch of `CallLimit(t)` |
| `rule deny @external when tainted and private` | a disjunct of `Denied(t)`: `t \in ExternalTools /\ tainted /\ private` |
| `rule approve @destructive` | a disjunct of `NeedsApproval(t)` |
| `assert never @external when tainted and private` | `\A e \in log : ~(e.tool \in ExternalTools /\ e.tainted /\ e.private)` |
| `assert approved @destructive` | `\A e \in log : e.tool \in DestructiveTools => e.approved` |
| `assert at-most 1 issue_refund` | `\A t \in {"issue_refund"} : effects[t] <= 1` |
| `assert terminates` | `<>(phase \in {"done", "stopped"})` |

`log` is a history variable (module 04): a record of real-world effects,
each capturing the tool, the context flags at that moment and whether a
human had approved the call. Assertions are statements about the log, never
about the mechanism — the principle from module 12.

### Keeping the model small

Three decisions keep the generated model finite and quick to check. Each is
module 10's advice — keep only the state the property needs — applied by
the compiler.

- **The log records only forbidden effects.** A complete history would be
  the obvious thing to keep, but the number of possible histories grows as
  2^(tools × contexts). Every `never` and `approved` assertion asks one
  question — "did something forbidden happen?" — so the generated
  `Forbidden(e)` lists what the assertions rule out, and only such entries
  are logged. The log stays empty unless something has gone wrong.
- **Effects are counted only for tools some `at-most` assertion names**
  (`Counted`), and the counters **saturate** at one more than the largest
  bound (`EffectCap`). "2 or more" is all an `at-most 1` check needs.
- **Steps are not counted when there is no `limit steps`.** The state
  space stays finite even though runs may be infinite — which is what lets
  TLC find the loop that violates `assert terminates`.

`trellis check` goes one step further: it generates a separate model for
each assertion, recording only what that assertion asks about.

## What Trellis does not do

Honesty about scope matters more for a verification tool than for most.

- **Tool arguments are not modelled.** A call is identified by its tool.
  The "approved `delete(tmp)`, ran `delete(prod)`" bug of module 12 is
  invisible; `assert approved` means "a human approved a call to this
  tool, this time".
- **One instance of each agent, no recursion.** A sub-agent that is busy
  cannot be started again until it is idle, and delegation graphs are
  acyclic. Agents share no artefacts except through briefs and results
  (module 13's shared workspace is not modelled).
- **Context flows coarsely between agents.** A brief carries all of the
  caller's flags and a result all of the sub-agent's. A harness that passes
  only a fixed template, or sanitises results, is safer than Trellis can
  show.
- **Two context flags.** No finer-grained data labels, no declassification
  or sanitising.
- **No crashes of the harness itself**, only tool timeouts.
- **The human is unconstrained.** Trellis proves a human was *asked*, not
  that the human decided well.
- **It verifies the policy, not your code.** That your harness implements
  these rules — that `send_email` really is the only tool that sends
  anything out — is your obligation.
- **Liveness counterexamples are not minimal.** TLC's traces for
  `assert terminates` can be long; the last line says where the loop is.
- **Async interleavings cost states.** Many async sub-agents that are all
  allowed many steps can make checking slow (see *Cost* above).

When you hit one of these limits, `trellis compile` and continue by hand in
TLA+. That is the intended path: the DSL covers the common case, and the
language underneath is there for everything else.

## Files

```
trellis/
  trellis.py                 the compiler and checker (Python, standard library only)
  examples/
    refund_bot.trellis           passes
    refund_bot_unsafe.trellis    four assertions fail, four scenarios
    research_bot.trellis         the lethal trifecta, with a blunt policy
    support_desk.trellis         an orchestrator with a sync and an async sub-agent
    support_desk_unsafe.trellis  the same, three ways to break it once agents call each other
    research_team.trellis        three levels of agents, parallel async scouts
    generated/                   compiled output, kept in the repo to read
  tests/test_trellis.py          parser tests; single-agent verdicts under the multi-agent semantics
  bench/scaling.py               checking cost as sub-agents are added
```
