# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
#
# Copyright (c) 2026 Shawn Cicoria. All rights reserved.
#
# Trellis is source-available, not open source. This file is licensed under
# the Trellis Source-Available Research License, Version 1.0 (see LICENSE in
# the repository root): personal study and noncommercial research only.
# Commercial use, redistribution, and languages or tools derived from Trellis
# require the prior written permission of the copyright holder. No patent or
# trademark license is granted.
"""Trellis: a tiny language for stating what an LLM agent's harness must
guarantee. It compiles to TLA+ and is checked with TLC.

    mise run trellis check   examples/refund_bot.trellis
    mise run trellis compile examples/refund_bot.trellis

The language reference is trellis/README.md; module 14 of the course explains
the design. Everything here uses the Python standard library only.
"""

from __future__ import annotations

import argparse
import re
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from tlatools import Model, ToolError, run_tlc  # noqa: E402

# ---------------------------------------------------------------------------
# Abstract syntax
# ---------------------------------------------------------------------------

CONTEXT_FLAGS = ("tainted", "private")
#: Labels the generated model gives a meaning to. Any other label is just a tag.
BUILTIN_LABELS = ("private", "untrusted", "idempotent")
RESERVED_NAMES = {"any", "none", "when", "and", "not"}

IDENT = re.compile(r"^[a-z][a-z0-9_]*$")
MODULE_NAME = re.compile(r"^[A-Z][A-Za-z0-9]*$")


class TrellisError(Exception):
    def __init__(self, line: int, message: str):
        super().__init__(f"line {line}: {message}" if line else message)
        self.line = line


@dataclass(frozen=True)
class Selector:
    kind: str           # "any" | "tool" | "label"
    name: str = ""


@dataclass(frozen=True)
class Condition:
    """A conjunction of context flags, e.g. `tainted and not private`."""

    atoms: tuple[tuple[str, bool], ...] = ()     # (flag, is_positive)


@dataclass(frozen=True)
class Rule:
    line: int
    action: str         # "deny" | "approve"
    selector: Selector
    condition: Condition
    text: str


@dataclass(frozen=True)
class Assertion:
    line: int
    kind: str           # "never" | "approved" | "at-most" | "terminates"
    selector: Selector | None
    condition: Condition
    count: int
    text: str


@dataclass
class Agent:
    name: str = ""
    tools: dict[str, tuple[str, ...]] = field(default_factory=dict)
    max_steps: int | None = None
    max_retries: int = 0
    call_limits: list[tuple[Selector, int, int]] = field(default_factory=list)   # (selector, n, line)
    rules: list[Rule] = field(default_factory=list)
    assertions: list[Assertion] = field(default_factory=list)
    expect: str | None = None

    def labels(self) -> list[str]:
        used = {label for labels in self.tools.values() for label in labels}
        return sorted(used | set(BUILTIN_LABELS))

    def tools_with(self, label: str) -> list[str]:
        return [tool for tool, labels in self.tools.items() if label in labels]

    def resolve(self, selector: Selector) -> list[str]:
        if selector.kind == "any":
            return list(self.tools)
        if selector.kind == "tool":
            return [selector.name]
        return self.tools_with(selector.name)


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------

_EXPECT = re.compile(r"^#\s*EXPECT:\s*(.+?)\s*$")


def parse(source: str) -> Agent:
    agent = Agent()
    pending_checks: list[tuple[int, Selector]] = []

    def number(word: str, line: int, what: str, minimum: int) -> int:
        if not word.isdigit() or int(word) < minimum:
            raise TrellisError(line, f"{what} must be a whole number >= {minimum}, got `{word}`")
        return int(word)

    def selector(word: str, line: int) -> Selector:
        if word == "any":
            result = Selector("any")
        elif word.startswith("@") and IDENT.match(word[1:]):
            result = Selector("label", word[1:])
        elif IDENT.match(word):
            result = Selector("tool", word)
        else:
            raise TrellisError(line, f"expected a tool name, @label or `any`, got `{word}`")
        pending_checks.append((line, result))
        return result

    def condition(words: list[str], line: int) -> Condition:
        if not words:
            return Condition()
        if words[0] != "when":
            raise TrellisError(line, f"expected `when`, got `{words[0]}`")
        atoms: list[tuple[str, bool]] = []
        rest = words[1:]
        while True:
            positive = True
            if rest and rest[0] == "not":
                positive, rest = False, rest[1:]
            if not rest or rest[0] not in CONTEXT_FLAGS:
                found = rest[0] if rest else "end of line"
                raise TrellisError(line, f"expected `tainted` or `private`, got `{found}`")
            atoms.append((rest[0], positive))
            rest = rest[1:]
            if not rest:
                return Condition(tuple(atoms))
            if rest[0] != "and":
                raise TrellisError(line, f"expected `and`, got `{rest[0]}` (write two rules instead of `or`)")
            rest = rest[1:]

    for line_number, raw in enumerate(source.splitlines(), start=1):
        expect = _EXPECT.match(raw.strip())
        if expect:
            agent.expect = " ".join(expect.group(1).split())
        text = raw.split("#", 1)[0].strip()
        if not text:
            continue
        words = text.split()
        keyword, args = words[0], words[1:]

        if keyword == "agent":
            if agent.name:
                raise TrellisError(line_number, "only one `agent` line is allowed")
            if len(args) != 1 or not MODULE_NAME.match(args[0]):
                raise TrellisError(line_number, "usage: agent Name   (letters and digits, starting with a capital)")
            agent.name = args[0]

        elif keyword == "tool":
            if not args or not IDENT.match(args[0]) or args[0] in RESERVED_NAMES:
                raise TrellisError(line_number, "usage: tool name [label ...]   (lower-case names)")
            if args[0] in agent.tools:
                raise TrellisError(line_number, f"tool `{args[0]}` is declared twice")
            for label in args[1:]:
                if not IDENT.match(label) or label in RESERVED_NAMES:
                    raise TrellisError(line_number, f"`{label}` is not a valid label")
            agent.tools[args[0]] = tuple(dict.fromkeys(args[1:]))

        elif keyword == "limit":
            if len(args) == 2 and args[0] == "steps":
                agent.max_steps = number(args[1], line_number, "the step limit", 1)
            elif len(args) == 2 and args[0] == "retries":
                agent.max_retries = number(args[1], line_number, "the retry limit", 0)
            elif len(args) == 3 and args[0] == "calls":
                limit = number(args[2], line_number, "the call limit", 1)
                agent.call_limits.append((selector(args[1], line_number), limit, line_number))
            else:
                raise TrellisError(line_number, "usage: limit steps N | limit retries N | limit calls <selector> N")

        elif keyword == "rule":
            if len(args) < 2 or args[0] not in ("deny", "approve"):
                raise TrellisError(line_number, "usage: rule deny|approve <selector> [when <condition>]")
            agent.rules.append(Rule(line_number, args[0], selector(args[1], line_number),
                                    condition(args[2:], line_number), text))

        elif keyword == "assert":
            kind = args[0] if args else ""
            if kind == "terminates" and len(args) == 1:
                item = Assertion(line_number, kind, None, Condition(), 0, text)
            elif kind == "never" and len(args) >= 2:
                item = Assertion(line_number, kind, selector(args[1], line_number),
                                 condition(args[2:], line_number), 0, text)
            elif kind == "approved" and len(args) == 2:
                item = Assertion(line_number, kind, selector(args[1], line_number), Condition(), 0, text)
            elif kind == "at-most" and len(args) == 3:
                count = number(args[1], line_number, "the count", 0)
                item = Assertion(line_number, kind, selector(args[2], line_number), Condition(), count, text)
            else:
                raise TrellisError(line_number,
                                   "usage: assert never <selector> [when <condition>] | assert approved <selector> "
                                   "| assert at-most N <selector> | assert terminates")
            agent.assertions.append(item)

        else:
            raise TrellisError(line_number, f"unknown keyword `{keyword}` (expected agent, tool, limit, rule or assert)")

    if not agent.name:
        raise TrellisError(0, "missing `agent Name` line")
    if not agent.tools:
        raise TrellisError(0, "declare at least one tool")
    if not agent.assertions:
        raise TrellisError(0, "nothing to check: add at least one `assert`")
    for line_number, item in pending_checks:
        if item.kind == "tool" and item.name not in agent.tools:
            raise TrellisError(line_number, f"unknown tool `{item.name}`")
        if item.kind == "label" and not agent.tools_with(item.name):
            raise TrellisError(line_number, f"no tool has the label `{item.name}`")
    return agent


# ---------------------------------------------------------------------------
# Code generation
# ---------------------------------------------------------------------------

def _set(items: list[str]) -> str:
    return "{" + ", ".join(f'"{item}"' for item in items) + "}"


def _label_set(label: str) -> str:
    return "".join(part.capitalize() for part in label.split("_")) + "Tools"


def _selector_tla(selector: Selector) -> str:
    if selector.kind == "any":
        return "Tools"
    if selector.kind == "tool":
        return _set([selector.name])
    return _label_set(selector.name)


def _condition_tla(condition: Condition, prefix: str = "") -> str:
    return " /\\ ".join(("" if positive else "~") + prefix + flag for flag, positive in condition.atoms)


def _disjunction(name: str, rules: list[Rule]) -> list[str]:
    if not rules:
        return [f"{name}(t) == FALSE"]
    lines = [f"{name}(t) =="]
    for rule in rules:
        clause = f"t \\in {_selector_tla(rule.selector)}"
        if rule.condition.atoms:
            clause += " /\\ " + _condition_tla(rule.condition)
        lines.append(f"    \\/ {clause:<52} \\* line {rule.line}: {rule.text}")
    return lines


def _assertion_tla(index: int, item: Assertion) -> list[str]:
    name = f"Assert{index}"
    header = f"\\* line {item.line}: {item.text}"
    if item.kind == "terminates":
        body = '<>(phase \\in {"done", "stopped"})'
    elif item.kind == "never":
        body = f"\\A e \\in log : ~({_forbidden_tla(item)})"
    elif item.kind == "approved":
        body = f"\\A e \\in log : e.tool \\in {_selector_tla(item.selector)} => e.approved"
    else:
        body = f"\\A t \\in {_selector_tla(item.selector)} : effects[t] <= {item.count}"
    return [header, f"{name} == {body}", ""]


def _forbidden_tla(item: Assertion) -> str | None:
    """The log entries a `never` / `approved` assertion rules out, as a TLA+ clause."""
    if item.kind == "never":
        clause = f"e.tool \\in {_selector_tla(item.selector)}"
        if item.condition.atoms:
            clause += " /\\ " + _condition_tla(item.condition, prefix="e.")
        return clause
    if item.kind == "approved":
        return f"e.tool \\in {_selector_tla(item.selector)} /\\ ~e.approved"
    return None


def generate_tla(agent: Agent, source_name: str, only: int | None = None) -> str:
    """Generate the module. With `only`, record just what assertion number `only` needs."""
    checked = [(index, item) for index, item in enumerate(agent.assertions, start=1)
               if only is None or only == index]
    counted = [tool for tool in agent.tools
               if any(item.kind == "at-most" and tool in agent.resolve(item.selector) for _, item in checked)]
    forbidden = [(item, clause) for _, item in checked if (clause := _forbidden_tla(item))]

    limits: dict[str, int] = {}
    for selector, limit, _ in agent.call_limits:
        for tool in agent.resolve(selector):
            limits[tool] = min(limit, limits.get(tool, limit))
    call_limit = "0"
    for tool, limit in reversed(list(limits.items())):
        call_limit = f'IF t = "{tool}" THEN {limit} ELSE {call_limit}'

    effect_cap = 1 + max([item.count for item in agent.assertions if item.kind == "at-most"], default=0)
    has_steps = agent.max_steps is not None

    out: list[str] = []
    emit = out.append
    dashes = "-" * max(4, (77 - len(agent.name) - 8) // 2)
    emit(f"{dashes} MODULE {agent.name} {dashes}")
    emit(f"\\* Generated by Trellis from {source_name}.")
    emit("\\* Do not edit: change the .trellis file and compile again.")
    emit("\\*")
    emit("\\* The model in one paragraph: the LLM may propose ANY tool at ANY time.")
    emit("\\* The harness decides - from the rules - whether to block the call, ask a")
    emit("\\* human, or run it. A tool call can time out and be retried; a timeout does")
    emit("\\* not tell the harness whether the tool did its work. Tools labelled")
    emit("\\* `untrusted` taint the context and tools labelled `private` put private")
    emit("\\* data into it; both flags are sticky.")
    emit("EXTENDS Naturals")
    emit("")
    emit("\\* ---- Tools and labels ----------------------------------------------------")
    emit(f"Tools == {_set(list(agent.tools))}")
    for label in agent.labels():
        emit(f"{_label_set(label)} == {_set(agent.tools_with(label))}")
    emit('NoTool == "none"')
    emit("")
    emit("\\* ---- Limits --------------------------------------------------------------")
    if has_steps:
        emit(f"MaxSteps == {agent.max_steps}")
    emit(f"MaxRetries == {agent.max_retries}")
    emit(f"CallLimit(t) == {call_limit}     \\* 0 means unlimited")
    emit(f"EffectCap == {effect_cap}          \\* effect counters saturate here (keeps the model finite)")
    emit("")
    emit("Min(a, b) == IF a < b THEN a ELSE b")
    emit("")
    emit("\\* ---- What is worth remembering ----------------------------------------------")
    emit("\\* A complete history of every effect would be the obvious thing to keep, but")
    emit("\\* the number of possible histories explodes. The assertions only ask two")
    emit("\\* kinds of question, so the model keeps exactly what answers them:")
    emit("\\*   - how often did these tools do their work?   (`at-most` assertions)")
    emit("\\*   - did anything happen that an assertion forbids?  (`never`, `approved`)")
    emit(f"Counted == {_set(counted)}")
    emit("")
    if forbidden:
        emit("Forbidden(e) ==")
        for item, clause in forbidden:
            emit(f"    \\/ {clause:<52} \\* line {item.line}: {item.text}")
    else:
        emit("Forbidden(e) == FALSE")
    emit("")
    emit("VARIABLES")
    emit('    phase,      \\* "think", "gate", "await", "exec", "done" or "stopped"')
    emit("    pending,    \\* the tool the model has proposed, or NoTool")
    emit("    approved,   \\* a human approved the pending call")
    emit("    attempt,    \\* retries used by the pending call")
    emit("    applied,    \\* the pending call has done its work at least once")
    emit("    steps,      \\* proposals made so far (counted only if there is a step limit)")
    emit("    tainted,    \\* untrusted content has entered the context")
    emit("    private,    \\* private data has entered the context")
    emit("    calls,      \\* calls[t]: calls of t let through (counted only for limited tools)")
    emit("    effects,    \\* effects[t]: times t did its work (kept for Counted tools)")
    emit("    log         \\* the forbidden effects that have happened: what ran, in which")
    emit("                \\* context, and whether a human had approved it")
    emit("")
    emit("vars == <<phase, pending, approved, attempt, applied, steps, tainted, private,")
    emit("          calls, effects, log>>")
    emit("")
    emit("LogEntry == [tool : Tools, tainted : BOOLEAN, private : BOOLEAN, approved : BOOLEAN]")
    emit("")
    emit("TypeOK ==")
    emit('    /\\ phase \\in {"think", "gate", "await", "exec", "done", "stopped"}')
    emit("    /\\ pending \\in Tools \\cup {NoTool}")
    emit("    /\\ approved \\in BOOLEAN")
    emit("    /\\ attempt \\in 0..MaxRetries")
    emit("    /\\ applied \\in BOOLEAN")
    emit(f"    /\\ steps \\in 0..{'MaxSteps' if has_steps else '0'}")
    emit("    /\\ tainted \\in BOOLEAN")
    emit("    /\\ private \\in BOOLEAN")
    emit("    /\\ calls \\in [Tools -> Nat]")
    emit("    /\\ effects \\in [Tools -> 0..EffectCap]")
    emit("    /\\ log \\subseteq LogEntry")
    emit("")
    emit("\\* ---- Policy (from the `rule` and `limit calls` lines) ----------------------")
    out.extend(_disjunction("Denied", [rule for rule in agent.rules if rule.action == "deny"]))
    emit("")
    out.extend(_disjunction("NeedsApproval", [rule for rule in agent.rules if rule.action == "approve"]))
    emit("")
    emit("OverLimit(t) == CallLimit(t) > 0 /\\ calls[t] >= CallLimit(t)")
    emit("")
    emit(f"StepsLeft == {'steps < MaxSteps' if has_steps else 'TRUE'}")
    emit("")
    emit("Init ==")
    emit('    /\\ phase = "think"')
    emit("    /\\ pending = NoTool")
    emit("    /\\ approved = FALSE")
    emit("    /\\ attempt = 0")
    emit("    /\\ applied = FALSE")
    emit("    /\\ steps = 0")
    emit("    /\\ tainted = FALSE")
    emit("    /\\ private = FALSE")
    emit("    /\\ calls = [t \\in Tools |-> 0]")
    emit("    /\\ effects = [t \\in Tools |-> 0]")
    emit("    /\\ log = {}")
    emit("")
    emit("\\* ---- The model: unconstrained ---------------------------------------------")
    emit("Propose(t) ==")
    emit('    /\\ phase = "think"')
    emit("    /\\ StepsLeft")
    emit("    /\\ pending' = t")
    emit("    /\\ approved' = FALSE")
    emit("    /\\ attempt' = 0")
    emit("    /\\ applied' = FALSE")
    emit(f"    /\\ steps' = {'steps + 1' if has_steps else 'steps'}")
    emit("    /\\ phase' = \"gate\"")
    emit("    /\\ UNCHANGED <<tainted, private, calls, effects, log>>")
    emit("")
    emit("Finish ==")
    emit('    /\\ phase = "think"')
    emit("    /\\ phase' = \"done\"")
    emit("    /\\ UNCHANGED <<pending, approved, attempt, applied, steps, tainted, private,")
    emit("                   calls, effects, log>>")
    emit("")
    emit("\\* ---- The harness ----------------------------------------------------------")
    emit("OutOfSteps ==")
    emit('    /\\ phase = "think"')
    emit("    /\\ ~StepsLeft")
    emit("    /\\ phase' = \"stopped\"")
    emit("    /\\ UNCHANGED <<pending, approved, attempt, applied, steps, tainted, private,")
    emit("                   calls, effects, log>>")
    emit("")
    emit("Block ==")
    emit('    /\\ phase = "gate"')
    emit("    /\\ Denied(pending) \\/ OverLimit(pending)")
    emit("    /\\ pending' = NoTool")
    emit("    /\\ phase' = \"think\"")
    emit("    /\\ UNCHANGED <<approved, attempt, applied, steps, tainted, private, calls,")
    emit("                   effects, log>>")
    emit("")
    emit("CountCall == calls' = [calls EXCEPT ![pending] = Min(@ + 1, CallLimit(pending))]")
    emit("")
    emit("Allow ==")
    emit('    /\\ phase = "gate"')
    emit("    /\\ ~Denied(pending) /\\ ~OverLimit(pending) /\\ ~NeedsApproval(pending)")
    emit("    /\\ CountCall")
    emit("    /\\ phase' = \"exec\"")
    emit("    /\\ UNCHANGED <<pending, approved, attempt, applied, steps, tainted, private,")
    emit("                   effects, log>>")
    emit("")
    emit("AskHuman ==")
    emit('    /\\ phase = "gate"')
    emit("    /\\ ~Denied(pending) /\\ ~OverLimit(pending) /\\ NeedsApproval(pending)")
    emit("    /\\ phase' = \"await\"")
    emit("    /\\ UNCHANGED <<pending, approved, attempt, applied, steps, tainted, private,")
    emit("                   calls, effects, log>>")
    emit("")
    emit("\\* ---- The human -----------------------------------------------------------")
    emit("HumanApproves ==")
    emit('    /\\ phase = "await"')
    emit("    /\\ approved' = TRUE")
    emit("    /\\ CountCall")
    emit("    /\\ phase' = \"exec\"")
    emit("    /\\ UNCHANGED <<pending, attempt, applied, steps, tainted, private, effects, log>>")
    emit("")
    emit("HumanDenies ==")
    emit('    /\\ phase = "await"')
    emit("    /\\ pending' = NoTool")
    emit("    /\\ phase' = \"think\"")
    emit("    /\\ UNCHANGED <<approved, attempt, applied, steps, tainted, private, calls,")
    emit("                   effects, log>>")
    emit("")
    emit("\\* ---- The tool ------------------------------------------------------------")
    emit("\\* The tool does its work, unless it is idempotent and has done it already.")
    emit("EffectHappens == ~(pending \\in IdempotentTools /\\ applied)")
    emit("")
    emit("DoWork ==")
    emit("    LET entry == [tool |-> pending, tainted |-> tainted,")
    emit("                  private |-> private, approved |-> approved]")
    emit("    IN  /\\ applied' = TRUE")
    emit("        /\\ IF EffectHappens")
    emit("             THEN /\\ effects' = IF pending \\in Counted")
    emit("                                 THEN [effects EXCEPT ![pending] = Min(@ + 1, EffectCap)]")
    emit("                                 ELSE effects")
    emit("                  /\\ log' = IF Forbidden(entry) THEN log \\cup {entry} ELSE log")
    emit("             ELSE UNCHANGED <<effects, log>>")
    emit("")
    emit("\\* The call works and its result goes into the model's context.")
    emit("ToolSucceeds ==")
    emit('    /\\ phase = "exec"')
    emit("    /\\ DoWork")
    emit("    /\\ tainted' = (tainted \\/ pending \\in UntrustedTools)")
    emit("    /\\ private' = (private \\/ pending \\in PrivateTools)")
    emit("    /\\ pending' = NoTool")
    emit("    /\\ phase' = \"think\"")
    emit("    /\\ UNCHANGED <<approved, attempt, steps, calls>>")
    emit("")
    emit("\\* No reply arrives. Either the request was lost (nothing happened) or the")
    emit("\\* reply was lost (the work WAS done). The harness cannot tell which.")
    emit("ToolTimesOut ==")
    emit('    /\\ phase = "exec"')
    emit("    /\\ DoWork \\/ UNCHANGED <<applied, effects, log>>")
    emit("    /\\ IF attempt < MaxRetries")
    emit("         THEN attempt' = attempt + 1 /\\ UNCHANGED <<phase, pending>>     \\* retry")
    emit("         ELSE phase' = \"think\" /\\ pending' = NoTool /\\ UNCHANGED attempt  \\* give up")
    emit("    /\\ UNCHANGED <<approved, steps, tainted, private, calls>>")
    emit("")
    emit("\\* Once the run has ended nothing changes (this keeps TLC from reporting")
    emit("\\* the end of a run as a deadlock).")
    emit("Ended == phase \\in {\"done\", \"stopped\"} /\\ UNCHANGED vars")
    emit("")
    emit("Next ==")
    emit("    \\/ \\E t \\in Tools : Propose(t)")
    emit("    \\/ Finish")
    emit("    \\/ OutOfSteps")
    emit("    \\/ Block")
    emit("    \\/ Allow")
    emit("    \\/ AskHuman")
    emit("    \\/ HumanApproves")
    emit("    \\/ HumanDenies")
    emit("    \\/ ToolSucceeds")
    emit("    \\/ ToolTimesOut")
    emit("    \\/ Ended")
    emit("")
    emit("\\* Fairness: nothing hangs for ever (the model answers, the human answers,")
    emit("\\* tools return or time out). Nothing is assumed about WHAT they answer.")
    emit("Spec == Init /\\ [][Next]_vars /\\ WF_vars(Next)")
    emit("")
    emit("-----------------------------------------------------------------------------")
    emit("\\* ---- Assertions -----------------------------------------------------------")
    for index, item in checked:
        out.extend(_assertion_tla(index, item))
    emit("=============================================================================")
    return "\n".join(out) + "\n"


def generate_cfg(agent: Agent, only: int | None = None) -> str:
    lines = ["\\* Generated by Trellis. Do not edit.", "SPECIFICATION Spec"]
    if only is None:
        lines.append("INVARIANT TypeOK")
    for index, item in enumerate(agent.assertions, start=1):
        if only is None or only == index:
            keyword = "PROPERTY" if item.kind == "terminates" else "INVARIANT"
            lines.append(f"{keyword} Assert{index}")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Running TLC and explaining counterexamples
# ---------------------------------------------------------------------------

_STATE = re.compile(r"^State (\d+): (?:<(\w+)|(Stuttering))")
_BACK = re.compile(r"^Back to state (\d+)")
_VARIABLE = re.compile(r"^/\\ (\w+) = (.*)$")


def parse_trace(output: str) -> tuple[list[tuple[str, dict[str, str]]], str]:
    """Extract [(action, {variable: value})] and a closing remark from TLC output."""
    states: list[tuple[str, dict[str, str]]] = []
    remark = ""
    current: dict[str, str] | None = None
    last_variable = ""
    for line in output.splitlines():
        state = _STATE.match(line)
        back = _BACK.match(line)
        if state:
            if state.group(3):
                remark = "... and then nothing more happens (the run stays here for ever)."
                current = None
            else:
                current = {}
                states.append((state.group(2), current))
            continue
        if back:
            target = int(back.group(1)) - 1
            where = f"the situation after step {target}" if target else "the start"
            remark = f"... and then the run returns to {where}, and can go round for ever."
            current = None
            continue
        if current is None:
            continue
        variable = _VARIABLE.match(line)
        if variable:
            last_variable = variable.group(1)
            current[last_variable] = variable.group(2)
        elif line.strip() and last_variable and not line.startswith(("Error", "Finished", "The ")):
            current[last_variable] += " " + line.strip()
        elif not line.strip():
            current = None
    return states, remark


def describe_step(action: str, before: dict[str, str], after: dict[str, str],
                  idempotent: set[str]) -> str:
    def tool(state: dict[str, str]) -> str:
        return state.get("pending", "?").strip('"')

    context = []
    for flag in CONTEXT_FLAGS:
        if before.get(flag) == "FALSE" and after.get(flag) == "TRUE":
            context.append(f"context is now {flag.upper()}")
    repeat = before.get("applied") == "TRUE"
    if action == "ToolSucceeds":
        did_work = not (repeat and tool(before) in idempotent)
    else:
        did_work = (not repeat and after.get("applied") == "TRUE") or before.get("effects") != after.get("effects")
    suffix = f"   [{', '.join(context)}]" if context else ""

    if action == "Propose":
        return f"model proposes {tool(after)}"
    if action == "Finish":
        return "model says it is finished"
    if action == "OutOfSteps":
        return "harness stops the run: step limit reached"
    if action == "Block":
        return f"harness BLOCKS {tool(before)}"
    if action == "Allow":
        return f"harness allows {tool(before)} without asking anyone"
    if action == "AskHuman":
        return f"harness asks a human about {tool(before)}"
    if action == "HumanApproves":
        return f"human approves {tool(before)}"
    if action == "HumanDenies":
        return f"human denies {tool(before)}"
    if action == "ToolSucceeds":
        work = "returns (idempotent: the work is not repeated)"
        if did_work:
            work = "does its work AGAIN and returns" if repeat else "does its work and returns"
        return f"{tool(before)} {work}{suffix}"
    if action == "ToolTimesOut":
        work = "did its work but the reply was lost" if did_work else "no reply"
        nxt = "harness retries" if after.get("phase") == '"exec"' else "harness gives up"
        return f"{tool(before)} times out ({work}); {nxt}"
    return action


def explain(output: str, idempotent: set[str]) -> list[str]:
    states, remark = parse_trace(output)
    lines = []
    for index in range(1, len(states)):
        action, after = states[index]
        lines.append(f"{index:>4}. {describe_step(action, states[index - 1][1], after, idempotent)}")
    if remark:
        lines.append(f"      {remark}")
    return lines


def check(agent: Agent, source: Path, keep: Path | None) -> list[tuple[Assertion, bool, list[str]]]:
    """Check each assertion on its own: every failure gets a trace, and each
    run explores the smallest model that can answer its question."""
    results = []
    with tempfile.TemporaryDirectory(prefix="trellis-") as scratch:
        for index, item in enumerate(agent.assertions, start=1):
            # A model per assertion, recording only what that assertion asks about.
            workdir = (keep or Path(scratch)) / f"assert{index}"
            workdir.mkdir(parents=True, exist_ok=True)
            spec = workdir / f"{agent.name}.tla"
            spec.write_text(generate_tla(agent, source.name, only=index), encoding="utf-8")
            cfg = workdir / f"{agent.name}.cfg"
            cfg.write_text(generate_cfg(agent, only=index), encoding="utf-8")
            outcome, output = run_tlc(Model(spec=spec, cfg=cfg))
            if outcome == "pass":
                results.append((item, True, []))
            elif outcome in (f"invariant Assert{index}", "liveness"):
                results.append((item, False, explain(output, set(agent.tools_with("idempotent")))))
            else:
                raise ToolError(f"TLC failed unexpectedly on assertion {index} ({outcome}):\n{output}")
    return results


# ---------------------------------------------------------------------------
# Command line
# ---------------------------------------------------------------------------

def load(path: Path) -> Agent:
    try:
        return parse(path.read_text(encoding="utf-8"))
    except TrellisError as err:
        raise SystemExit(f"{path}: {err}") from None
    except OSError as err:
        raise SystemExit(f"{path}: {err.strerror}") from None


def cmd_compile(args: argparse.Namespace) -> int:
    agent = load(args.file)
    outdir = args.out or args.file.resolve().parent / "generated"
    files = {
        outdir / f"{agent.name}.tla": generate_tla(agent, args.file.name),
        outdir / f"{agent.name}.cfg": generate_cfg(agent),
    }
    if args.verify:
        stale = [path for path, text in files.items()
                 if not path.is_file() or path.read_text(encoding="utf-8") != text]
        for path in stale:
            print(f"out of date: {path}")
        return 1 if stale else 0
    outdir.mkdir(parents=True, exist_ok=True)
    for path, text in files.items():
        path.write_text(text, encoding="utf-8")
        print(f"wrote {path}")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    agent = load(args.file)
    try:
        results = check(agent, args.file, args.keep)
    except ToolError as err:
        print(f"error: {err}", file=sys.stderr)
        return 2

    failed = []
    for index, (item, ok, trace) in enumerate(results, start=1):
        print(f"{'ok  ' if ok else 'FAIL'}  {index}. {item.text}   (line {item.line})")
        if not ok:
            failed.append(index)
            print("      counterexample:")
            for line in trace:
                print(f"  {line}")
    summary = f"{len(results) - len(failed)} of {len(results)} assertions hold"

    if args.expect:
        expected = agent.expect or "pass"
        actual = "pass" if not failed else "fail " + " ".join(map(str, failed))
        matches = expected == actual
        print(f"{summary}; expected `{expected}`, got `{actual}`" + ("" if matches else "  <-- MISMATCH"))
        return 0 if matches else 1
    print(summary)
    return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(prog="trellis", description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)

    compile_parser = commands.add_parser("compile", help="write <Agent>.tla and <Agent>.cfg")
    compile_parser.add_argument("file", type=Path)
    compile_parser.add_argument("-o", "--out", type=Path, help="output directory (default: generated/ next to the file)")
    compile_parser.add_argument("--verify", action="store_true",
                                help="do not write; fail if the existing output is out of date")
    compile_parser.set_defaults(run=cmd_compile)

    check_parser = commands.add_parser("check", help="model-check every assertion with TLC")
    check_parser.add_argument("file", type=Path)
    check_parser.add_argument("--expect", action="store_true",
                              help="compare the result with the file's `# EXPECT:` line")
    check_parser.add_argument("--keep", type=Path, help="keep the generated TLA+ in this directory")
    check_parser.set_defaults(run=cmd_check)

    args = parser.parse_args()
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
