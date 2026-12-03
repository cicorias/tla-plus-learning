# TLA+ from Zero to Hero — and on to LLM systems

A self-paced course that takes a complete novice from "what is a state?" to
model-checking distributed protocols, and then applies the same tools to the
systems people build around large language models: agent loops, tool
permissions, human approval, prompt-injection defences, retries and
multi-agent handoffs.

Every specification in this repository is checked by the TLC model checker.
Many of them are *supposed* to fail — finding the bug is the lesson — and the
course's own test suite (`mise run check`) verifies that each one fails, or
passes, exactly as the lesson says.

## What you get

| | |
|---|---|
| **17 modules** | An overview, a lesson with checkpoints, runnable specs, homework and a quiz for each; the last is a capstone project |
| **Homework with solutions** | Starter specs that fail, and worked solutions that TLC accepts |
| **Quizzes** | Read them on GitHub (answers are folded away) or take them in the terminal |
| **A final exam** | 30 questions across the whole course |
| **[Glossary](GLOSSARY.md)** | Every term the course uses, in plain language |
| **[Cheat sheet](CHEATSHEET.md)** | TLA+, PlusCal and TLC syntax on one page |
| **[Trellis](trellis/README.md)** | A small language built for this course: describe an LLM agent's guardrails in ten lines, get TLA+ and a model-checked verdict |
| **A capstone project** | Specify and verify an LLM agent of your own |

> **License:** source-available for study and noncommercial research only.
> Commercial use needs written permission; patent and trademark rights are
> reserved. See [License](#license).

## Setup (5 minutes)

The course uses [mise](https://mise.jdx.dev) to install every tool (Java, the
TLA+ tools, `uv`) and to run every command. Scripts are Python run by `uv`, so
the same commands work on macOS and Linux, and are written to work on Windows
too (not yet tested there).

1. Install mise: <https://mise.jdx.dev/getting-started.html>. Use a recent
   version — the TLA+ tools are fetched with mise's `http` backend, so if
   `mise install` does not recognise it, run `mise self-update`.
2. In this directory:

   ```sh
   mise trust        # allow mise to read this repository's mise.toml
   mise install      # Java 21, uv, and tla2tools.jar (TLC, PlusCal translator)
   mise run doctor   # checks everything and model-checks one spec
   ```

| Command | What it does |
|---|---|
| `mise run tlc <Module.tla \| Module.variant.cfg>` | Model-check one spec |
| `mise run pcal <Module.tla>` | Translate PlusCal to TLA+ in place |
| `mise run quiz <NN \| final>` | Take a quiz in the terminal |
| `mise run trellis check <file.trellis>` | Check an agent description written in Trellis |
| `mise run check [filter ...]` | Verify every spec, quiz and Trellis example |

Commands work from any directory inside the repository; paths are relative
to where you are.

An editor plugin is optional but pleasant: search for "TLA+" in the VS Code
marketplace for syntax highlighting and a built-in way to run TLC.

## The path

Plan on roughly 60 hours for modules 00–15, plus 10–15 for the capstone. Do
the modules in order; each one uses ideas from the ones before it.

### Part 0 — Orientation

| # | Module | You will be able to |
|---|---|---|
| 00 | [Orientation](modules/00-orientation/README.md) | Say what TLA+ is for, and what it is not for; run the tools |

### Part I — Foundations

| # | Module | You will be able to |
|---|---|---|
| 01 | [States and behaviours](modules/01-states-and-behaviors/README.md) | Read a spec; run TLC; read an error trace |
| 02 | [The maths toolkit](modules/02-math-toolkit/README.md) | Use logic, sets and quantifiers fluently |
| 03 | [Actions and invariants](modules/03-actions-and-invariants/README.md) | Write `Init`/`Next`; state invariants; understand deadlock and stuttering |
| 04 | [Data structures](modules/04-data-structures/README.md) | Model with functions, records and sequences; use constants and models |
| 05 | [Concurrency and PlusCal](modules/05-concurrency-and-pluscal/README.md) | Model interleaved processes; find race conditions; write PlusCal |
| 06 | [Liveness and fairness](modules/06-liveness-and-fairness/README.md) | State "eventually" properties; choose weak or strong fairness |

### Part II — Distributed systems

| # | Module | You will be able to |
|---|---|---|
| 07 | [Messages and failures](modules/07-messages-and-failures/README.md) | Model lossy, duplicating, reordering networks; design idempotent receivers |
| 08 | [Two-phase commit and refinement](modules/08-two-phase-commit/README.md) | Specify *what* separately from *how*, and check one implements the other |
| 09 | [Consensus](modules/09-consensus/README.md) | Explain quorums; verify leader election; read the Paxos spec |
| 10 | [Model-checking craft](modules/10-model-checking-craft/README.md) | Tame state explosion; detect specs that pass for the wrong reason |

### Part III — Formal verification for LLM systems

| # | Module | You will be able to |
|---|---|---|
| 11 | [LLM systems as state machines](modules/11-llm-systems-as-state-machines/README.md) | Model an LLM as an unconstrained component; verify an agent loop |
| 12 | [Guardrails](modules/12-guardrails/README.md) | Verify approval gates and prompt-injection defences |
| 13 | [Reliable and multi-agent workflows](modules/13-reliable-and-multi-agent/README.md) | Verify crash recovery, retries and agent handoffs |
| 14 | [Trellis: a DSL over TLA+](modules/14-trellis-dsl/README.md) | Choose a higher-level language; use and extend the course's own |
| 15 | [LLM-assisted specification](modules/15-llm-assisted-specs/README.md) | Use an LLM to draft specs without being fooled by them |
| 16 | [Capstone](modules/16-capstone/README.md) | Specify and verify an LLM agent end to end |

Then take the [final exam](exams/final-exam.md) (`mise run quiz final`).

## How each module works

```
modules/NN-name/
  README.md        the lesson: overview, objectives, worked examples, checkpoints
  *.tla  *.cfg     the specs the lesson walks through (run them!)
  homework.md      exercises, with starter specs where useful
  quiz.md          multiple-choice check; aim for 80% before moving on
  solutions/       worked homework solutions (try first, then look)
```

(Module 00 has no solutions — its homework is setup and reflection — and
module 16, the capstone, has a brief, a rubric and reference material
instead of a quiz.)

Three habits make the course work:

1. **Run everything.** Reading a spec teaches less than breaking one. Each
   lesson tells you what to run and what to change.
2. **Predict before you run.** Before each TLC run, say out loud whether it
   will pass. Being wrong is how the intuition forms.
3. **Do the homework before opening `solutions/`.**

### The `EXPECT` convention

The first line of every `.cfg` file says what TLC should report:

```
\* EXPECT: pass
\* EXPECT: invariant NoOverdraft        (TLC finds a state that breaks it)
\* EXPECT: deadlock
\* EXPECT: liveness                     (an "eventually" property fails)
\* EXPECT: property                     (a refinement / step property fails)
\* EXPECT: assumption                   (an ASSUME is false)
```

`mise run tlc` prints the outcome next to the expectation, and
`mise run check` runs the lot.

## What this course means by "formal verification for LLMs"

It does **not** mean proving things about a neural network's weights, and it
does not mean proving that a model's answers are correct. It means proving
things about the **system around the model** — the loop, the permissions, the
approvals, the retries — under the assumption that the model itself may do
*anything*. That turns out to be both tractable and exactly where the
expensive failures happen. Module 11 makes the case in full.

## License

**Source-available, not open source.** Copyright © 2026 Shawn Cicoria. All
rights reserved.

This repository — the course and, in particular, **Trellis** — is published
under the [Trellis Source-Available Research License 1.0](LICENSE). In
short, and the license text governs:

- You may read it, run it and modify it privately for personal study,
  noncommercial teaching and research, and short evaluation.
- **Commercial use requires prior written permission.** So do
  redistribution and building a derived language or tool on Trellis.
- **No patent license and no trademark license are granted.** Trellis is
  the subject of ongoing research; rights in its design and in the name are
  reserved.

A few specifications adapted from published TLA+ examples are under the MIT
License instead; see [NOTICE](NOTICE). To ask about commercial use or any
other permission, contact the rights holder through
<https://github.com/cicorias>.

## Further reading

See [RESOURCES.md](RESOURCES.md) for books, videos and other tools.
