# Glossary

Every term the course uses, in plain language. The number in brackets is
the module where the term is introduced or matters most. Terms in *italics*
inside a definition have their own entry.

Jump to: [A](#a) · [B](#b) · [C](#c) · [D](#d) · [E](#e) · [F](#f) ·
[G](#g) · [H](#h) · [I](#i) · [L](#l) · [M](#m) · [N](#n) · [O](#o) ·
[P](#p) · [Q](#q) · [R](#r) · [S](#s) · [T](#t) · [U](#u) · [V](#v) ·
[W](#w)

## A

**Abstraction** [10] — Leaving out detail that cannot affect the property
being checked. The main weapon against *state explosion*, and the main
skill in specification.

**Acceptor** [09] — In Paxos, a server that votes on proposals. A value is
chosen when a *quorum* of acceptors has voted for it in the same *ballot*.

**Action** [03] — A formula describing one kind of step, relating the
current state (unprimed variables) to the next state (primed variables).
`Next` is usually a disjunction of actions.

**Agent** [11] — An LLM placed in a loop with tools: the model proposes an
action, the *harness* carries it out, the result is fed back.

**Agent loop** [11] — The cycle *think → propose a tool call → check →
execute → return the result → think*. Specified in `AgentLoop.tla`.

**Allowlist** [11] — The set of tools the *harness* is willing to run. The
model may ask for anything; only allowlisted tools execute.

**Always (`[]`)** [06] — Temporal operator: `[]P` holds of a behaviour if P
is true in every state of it.

**Apalache** [10, 14] — An alternative model checker for TLA+ that works
symbolically, using an SMT solver, instead of enumerating states.

**Approval gate** [12] — A point where the *harness* pauses and asks a
human before running a sensitive tool call. Sound only if what runs is
exactly what was shown.

**ASSUME** [02] — A statement about constants that must be true. TLC
checks every `ASSUME` before exploring.

**Assumption** [06, 11] — Anything a proof takes for granted about the
environment: *fairness*, the behaviour of a network, what a model will not
do. Every assumption is a place where the proof could fail to apply to
reality.

**At-least-once delivery** [07] — The sender retries until acknowledged,
so a message may arrive more than once. Needs an *idempotent* receiver.

**At-most-once delivery** [07] — The sender never retries, so a message
arrives once or not at all, and the sender may never learn which.

**Atomic commit** [08] — The problem of getting several participants to
all commit or all abort a transaction. Solved by *two-phase commit*.

**Atomicity** [05] — The property of happening in a single indivisible
step. Each TLA+ *action*, and each PlusCal *label*, is atomic. Choosing how
much to put in one step is the central modelling decision.

## B

**Ballot** [09] — In Paxos, a numbered round of voting. The same idea as a
*term* in Raft.

**Behaviour** [01] — An infinite sequence of states. A specification is a
formula that is true of some behaviours (the allowed ones) and false of the
rest.

**Blocking** [08] — A protocol blocks if a participant can be left unable
to proceed safely until some other participant recovers. *Two-phase commit*
blocks when the coordinator fails.

**Breadth-first search** [01] — The order in which TLC explores states by
default: all states one step from the start, then two steps, and so on.
This is why its safety counterexamples are as short as possible.

**Budget** [11] — A limit enforced by the *harness* on steps, tool calls,
tokens or money. Budgets make agent loops terminate, and make their models
finite.

## C

**Cardinality** [02] — The number of elements in a finite set.

**Check-then-act** [05, 12] — A bug pattern: a condition is checked in one
step and relied on in a later step, and something changes in between. Also
called *time of check to time of use* (TOCTOU). The lost update, the
tool-scoped approval and the expired lease are all instances.

**CHOOSE** [02] — `CHOOSE x \in S : P(x)` denotes one fixed, unspecified
element of S satisfying P. Deterministic: it never creates alternative
behaviours. Use `\E` for nondeterminism.

**Compare-and-swap** [13] — A storage operation that writes only if the
current value (or version) is what the writer expects; the atomic
building block of *optimistic concurrency*.

**Config file (`.cfg`)** [01] — The file that tells TLC what to check: the
specification, values for constants, invariants, properties. A spec plus a
config is a *model*.

**Consensus** [09] — The problem of getting a group of processes to agree
on a single value despite failures. Solved by Paxos, Raft and relatives.

**Constant** [04] — A value that is fixed for a whole behaviour but not
fixed by the specification — for example the set of servers. Given a value
in the *config file*.

**Constraint (state constraint)** [10] — A condition in the config that
tells TLC not to explore beyond states violating it. Bounds the *model*,
not the *spec*.

**Context (context window)** [11, 12] — What the model has been shown in
the current run: instructions, conversation, tool results. For
verification, what matters is which *kinds* of content have entered it —
see *taint*.

**Coordinator** [08] — See *transaction manager*.

**Counterexample** [00, 01] — A behaviour, allowed by the specification,
that violates a property. Also called an *error trace*. For safety
properties it is a finite path to a bad state; for liveness, a *lasso*.

**Crash** [07] — A failure in which a process stops and loses its
*volatile* state. Modelled as an action that resets some variables and
keeps the *durable* ones.

**CRDT** [07] — Conflict-free replicated data type: a data structure whose
merge operation is commutative, associative and idempotent, so replicas
converge regardless of delivery order or duplication.

**Critical section** [05] — A stretch of a process's code that must not be
executed by more than one process at a time. See *mutual exclusion*.

## D

**Deadlock** [03] — A reachable state in which no action is enabled. TLC
reports it by default. A bug in a system meant to run for ever; expected in
one meant to finish.

**Deadlock freedom** [06] — The property that the system as a whole can
always make progress. Weaker than *starvation freedom*.

**Definition override** [09] — A config-file line `Name <- OtherName` that
replaces a definition for one model, without editing the module.

**Deterministic** [02] — Having exactly one possible outcome. The
*harness* is deterministic code; the model is treated as the opposite.

**Domain** [04] — The set of values on which a function is defined.
`DOMAIN f`.

**DSL (domain-specific language)** [14] — A language for a narrow class of
problems, trading generality for brevity and readability. *Trellis* is a
DSL for agent guardrails.

**Durable state** [07, 13] — State that survives a *crash*: disk, a
database, a log. Contrast *volatile state*.

**Durable execution** [13] — Running a workflow so that it can resume
after a crash from a persisted record of completed steps. Re-executes
steps, so side effects need *idempotency*.

## E

**Effect** [03] — The part of an action that constrains primed variables:
what changes. Contrast *guard*. In Part III, also the real-world
consequence of a tool call.

**Enabled** [03, 06] — An action is enabled in a state if some next state
satisfies it — informally, if its *guard* is true. *Fairness* is defined in
terms of enabledness.

**Envelope** [11] — The set of things an agent system can be *guaranteed*
never to do, or always to do, whatever the model outputs. What Part III
verifies.

**Error trace** [01] — See *counterexample*.

**Eventually (`<>`)** [06] — Temporal operator: `<>P` holds of a behaviour
if P is true in at least one of its states. Carries no deadline.

**EXCEPT** [04] — `[f EXCEPT ![k] = v]` is the function equal to `f`
everywhere except at `k`. `@` inside it means the old value.

**Exactly-once** [07] — Not achievable as a property of message delivery.
Achievable as a property of *effects*: *at-least-once delivery* plus an
*idempotent* receiver.

**Exfiltration** [12] — Data leaving the system for a destination an
attacker controls.

**EXTENDS** [02] — Includes another module's definitions.
`EXTENDS Naturals, Sequences`.

## F

**Fairness** [06] — An *assumption* that an action which remains possible
is not ignored for ever. Required to prove any *liveness* property. See
*weak fairness*, *strong fairness*.

**Fencing token** [15] — A number that only increases, issued with each
lease or leadership grant and checked by the resource being protected, so
that a stale holder's requests are rejected. A *term* is a fencing token.

**FizzBee** [14] — A specification language with Python-like syntax and
its own model checker.

**FLP impossibility** [09] — The theorem (Fischer, Lynch, Paterson, 1985)
that no deterministic protocol can guarantee consensus terminates in an
asynchronous system where one process may crash.

**Formal verification** [00] — Establishing, by mathematical means rather
than by sampling, that a system (or a model of one) has a property.

**Function** [04] — A mapping from each element of a *domain* to a value.
TLA+'s version of an array, map or dictionary. Records and sequences are
functions.

## G

**Ground truth** [12] — What is actually the case, as opposed to what a
mechanism believes. Properties should be stated in terms of ground truth
(often held in a *history variable*), so that they can expose a faulty
mechanism.

**Guard** [03] — A conjunct of an action with no primed variables: the
condition under which the action can happen. Also *enabling condition*.

**Guardrail** [11, 12] — In this course: a restriction on an agent
enforced by *harness* code, and therefore independent of what the model
outputs. Instructions in a prompt are not guardrails in this sense.

## H

**Handoff** [13] — One agent passing a task to another. Unbounded handoffs
can *livelock*.

**Harness** [11] — The ordinary, deterministic software around a model:
the loop, tool dispatch, permission checks, budgets, retries, approvals.
Also *orchestrator*, *scaffold*. All verifiable guarantees live here.

**Hijacked** [12] — Of a model: following instructions planted by an
attacker in content it has read. Not observable by the harness, which is
why *taint* is tracked instead.

**History variable** [04] — A variable that the system does not need but
a property does: it records something about the past (what was received,
what ran) so that the property can be stated as an invariant.

**Human in the loop** [12] — A design in which a person must approve
certain actions. Moves responsibility; adds safety only if the person can
evaluate what they are shown.

## I

**Idempotent** [07] — An operation is idempotent if performing it twice
has the same effect as performing it once. The standard defence against
duplicated messages and retried steps.

**Idempotency key** [07, 13] — An identifier sent with a request so that
the receiver can recognise and ignore repeats. Must be identical on every
attempt and remembered *durably* by the receiver.

**Implication (`=>`)** [02] — `A => B` is false only when A is true and B
is false. True whenever A is false — see *vacuous truth*.

**Init** [01] — The formula describing the allowed initial states.

**INSTANCE** [08] — Imports another module, optionally substituting
expressions for its constants and variables (`WITH`). The mechanism for
*refinement* checks.

**Interleaving** [05] — The model of concurrency in which a behaviour is a
single sequence of steps, each taken by one process, in any order.

**Invariant** [01] — A state predicate that is true in every reachable
state. The commonest kind of *safety* property. `INVARIANT` in the config.

## L

**Label (PlusCal)** [05] — A named point in a PlusCal algorithm.
Everything from one label to the next is one atomic step.

**Label (Trellis)** [14] — A tag on a tool (`private`, `untrusted`,
`external`, …) used to select groups of tools in rules and assertions.

**Lasso** [06] — The shape of a liveness *counterexample*: a finite prefix
leading into a loop that repeats for ever.

**Leader election** [09] — Choosing one process to make decisions for a
group. Safe if no two processes are leader in the same *term*.

**Leads to (`~>`)** [06] — `P ~> Q`: whenever P holds, Q holds then or
later. Shorthand for `[](P => <>Q)`.

**Lease** [15] — A lock that expires after a time, so a crashed holder
does not block others for ever. Not safe for mutual exclusion by itself:
the holder can outlive the lease without knowing. See *fencing token*.

**Lethal trifecta** [12] — The combination of access to private data,
exposure to untrusted content, and an outbound channel, which together
make data theft by *prompt injection* possible. (The term is Simon
Willison's.)

**Liveness** [06] — A property saying that something good eventually
happens. Violated only by an infinite behaviour. Needs *fairness*.

**Livelock** [13] — A system that keeps taking steps but never makes
progress, such as agents handing a task back and forth for ever. A pure
*liveness* failure.

**LLM** [11] — Large language model. In this course, modelled as a
component that may produce any output its interface allows.

**Lost update** [05] — A *race condition* in which two processes read the
same value, each computes a new one, and the second write overwrites the
first.

## M

**Model** [04] — A specification together with a choice of constants and
properties: the concrete, finite thing TLC checks.

**Model checker** [00] — A program that explores all reachable states of a
model and checks properties in them. *TLC* is the one used here.

**Model value** [10] — A value in a config file written as a bare name
(`s1`), equal only to itself. Used for sets of interchangeable things, and
required for *symmetry*.

**Module** [01] — The unit of a TLA+ specification: a file `Name.tla`
beginning `---- MODULE Name ----`.

**Monitor** [14] — A piece of extra state that watches for a forbidden
event and records it. Trellis's log is a monitor.

**Mutation** [10] — A deliberate, small change to a spec, made to confirm
that a check notices it. A check that survives every mutation is not
checking anything.

**Mutual exclusion** [05] — The property that at most one process is in
its *critical section* at a time.

## N

**Next** [01] — The next-state relation: the formula describing the
allowed steps. Usually a disjunction of *actions*.

**Nondeterminism** [02, 03] — Having more than one possible next step.
Written with `\/` and `\E` in TLA+, `either` and `with` in PlusCal. The
means by which a spec says "any of these may happen", including
"the model may do anything".

## O

**Operator** [02] — A definition with parameters. `Max(S) == ...`.

**Optimistic concurrency** [13] — Letting writers proceed without locks
and rejecting a write if the data changed since it was read. Needs
*compare-and-swap* and a retry.

**Orchestrator** [11] — See *harness*.

**Over-approximation** [12] — A label or estimate that may say "yes" when
the truth is "no", but never the reverse. A sound *taint* label
over-approximates whether the model has been hijacked.

## P

**P (language)** [14] — A language for modelling systems as communicating
state machines, with a systematic testing tool.

**Paxos** [09] — Lamport's consensus protocol. The single-decree version
(`Paxos.tla`) chooses one value.

**PlusCal** [05] — An algorithm language resembling pseudocode that is
translated into TLA+. Written inside a comment in a `.tla` file.

**Prime (`'`)** [01] — `x'` is the value of x in the next state.

**Process** [05] — An independent thread of control in a concurrent
system. In PlusCal, declared with `process`.

**Program counter (`pc`)** [05] — A variable recording where each process
is in its code. Generated automatically by the PlusCal translator.

**Prompt injection** [12] — An attack in which instructions are hidden in
content the model reads (a web page, an email, a tool result) and the
model follows them.

**Proof obligation** [12, 16] — Something that must be true of the real
system for a verified model to apply to it — for instance, "this is the
only tool that can send data out".

**Property** [00] — A precise statement of something that should be true
of a system. *Safety* or *liveness*. `PROPERTY` in the config is used for
temporal properties.

## Q

**Quantifier** [02] — `\A` (for all) and `\E` (there exists).

**Quint** [14] — A specification language with the semantics of TLA+ and
a programming-language-like syntax with types.

**Quorum** [09] — A subset of processes large enough that any two quorums
overlap; usually a majority. Decisions need the agreement of a quorum, not
of everyone.

## R

**Race condition** [05] — A bug in which the outcome depends on the
relative order of steps of different processes.

**Raft** [09] — A consensus protocol designed for understandability,
organised around a strong leader and numbered *terms*.

**Reachable** [01] — A state is reachable if some behaviour of the spec
passes through it. Invariants are checked on reachable states only.

**Record** [04] — A function whose domain is a set of field names.
`[id |-> 1, kind |-> "order"]`.

**Refinement** [08] — Specification L refines (implements) specification H
if every behaviour of L, viewed through a *refinement mapping*, is a
behaviour of H. Checked by `INSTANCE` and a `PROPERTY`.

**Refinement mapping** [08] — The rule for computing the high-level
state from the low-level state. Given by `INSTANCE ... WITH`, or by
matching names.

**Replay** [12] — Using one authorisation for more than one action. Cured
by making authorisations single-use.

**Resource manager** [08] — A participant in *two-phase commit*: a
database or service that can prepare, commit and abort.

**Retry** [07, 13] — Sending a request again after a *timeout*. The cause
of duplicates; safe only with *idempotency*.

## S

**Safety** [06] — A property saying that nothing bad ever happens. A
violation is a finite trace ending in a bad state.

**Saturating counter** [14] — A counter that stops increasing at a
ceiling. Enough to answer "more than N?" while keeping the state space
finite.

**Selector (Trellis)** [14] — A way of naming tools in a rule or
assertion: a tool name, `@label`, or `any`.

**Sequence** [04] — A function whose domain is `1..n`: an ordered list.
`<<a, b, c>>`. Indexed from 1.

**Set** [02] — An unordered collection of distinct values.

**Simulation mode** [10] — TLC generating random behaviours instead of
exploring exhaustively. Finds bugs; proves nothing.

**Small scope hypothesis** [00, 10] — The empirical observation that most
design bugs appear in small instances of a system.

**Soundness** [12] — Of a label or analysis: never missing a real case.
Of a verification result: actually implying what it is taken to imply.

**Specification (spec)** [00] — A precise description of what a system
may do. In TLA+, a formula over behaviours, typically
`Init /\ [][Next]_vars` plus fairness.

**Starvation** [06] — A process waiting for ever while others proceed.
*Starvation freedom* is the property that every process that wants to
proceed eventually does.

**State** [01] — An assignment of a value to every variable: a snapshot
of the system.

**State explosion** [10] — The multiplicative growth of the number of
states with each added component. The main practical limit of model
checking.

**State machine** [01] — A system described by its possible states, its
initial states and its allowed transitions.

**State space** [01] — The set of all reachable states.

**Step** [01] — A pair of consecutive states in a behaviour.

**Sticky** [12] — Of a flag such as *taint*: once set, never cleared.

**Strong fairness (`SF`)** [06] — If an action is enabled infinitely
often, it is eventually taken. Needed when an action's guard flickers.

**Stuttering step** [03] — A step in which the variables of interest do
not change. Allowed by `[][Next]_vars`; essential to *refinement*; the
reason liveness needs *fairness*.

**Sub-agent** [12] — An agent started by another agent to do part of a
task, usually with its own context. Its output carries its *taint*.

**Symmetry** [10] — A reduction that treats states differing only by a
permutation of interchangeable values as one. Requires *model values*;
not to be used with liveness checking.

## T

**Taint** [12] — A label, maintained by the *harness*, recording that
untrusted content has entered a context (or been used to derive some
data). Must be *sound*, *sticky*, and propagate to anything derived.

**Temporal logic** [06] — Logic for statements about how things change
over time: *always*, *eventually*, *leads to*.

**Temporal property** [06] — A property of whole behaviours, written with
temporal operators.

**Term** [09] — In Raft-style protocols, a numbered period with at most
one leader. A logical clock for leadership, and a *fencing token*.

**Termination** [05, 11] — The *liveness* property that a process or run
eventually finishes.

**Timeout** [07] — Giving up on waiting. Modelled without a clock, as an
action that may occur at any time while waiting.

**TLA+** [00] — Leslie Lamport's language for specifying systems, based on
set theory and the Temporal Logic of Actions.

**TLAPS** [10] — The TLA+ Proof System, for machine-checked proofs that
hold for all sizes of a system rather than a finite model.

**TLC** [00] — The explicit-state model checker distributed with the TLA+
tools.

**Tool (agent)** [11] — A function the *harness* can run on the model's
behalf: search, read a file, send an email.

**Tool call** [11] — A request by the model to run a tool with given
arguments. For verification: a request/response exchange that may time
out, be retried, and take effect more than once.

**Trace** [01] — See *counterexample*.

**Transaction manager** [08] — The coordinator in *two-phase commit*.

**Trellis** [14] — The small *DSL* built for this course: tools, limits,
rules and assertions for an agent harness, compiled to TLA+.

**Two-phase commit (2PC)** [08] — An *atomic commit* protocol: collect
"prepared" from every participant, then tell all to commit, or tell all to
abort. Safe; *blocking*.

**TypeOK** [01] — The conventional name for an invariant stating what kind
of value each variable holds. TLA+ has no types, so this is how type
errors are caught.

## U

**UNCHANGED** [03] — `UNCHANGED <<x, y>>` means `x' = x /\ y' = y`.

**Unconstrained** [11] — Of the model in Part III: assumed able to take
any action its interface allows, at any time.

**Untrusted content** [12] — Text an attacker may have written: web pages,
incoming email, files from outside, the output of tools that read them.

## V

**Vacuous truth** [02, 10] — An implication with a false *if* part, or a
"for all" over an empty set, is true regardless of the rest. An invariant
that is vacuously true can never fail and checks nothing.

**Variable** [01] — A named component of the state, whose value may
differ from state to state.

**Volatile state** [07] — State lost in a *crash*: memory. Contrast
*durable state*.

## W

**Weak fairness (`WF`)** [06] — If an action is enabled continuously from
some point on, it is eventually taken.

**Wishful fairness** [13] — This course's name for assuming fairness of
something that is really a choice — above all an LLM's decision — which
turns the desired conclusion into an axiom.

**Witness** [03, 10] — A deliberately false claim that something never
happens, checked so that TLC's counterexample demonstrates it can. The
basic defence against specs that pass because nothing happens.
