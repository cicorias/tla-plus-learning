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
guarantee - for one agent, or for an orchestrator and the sub-agents it calls
synchronously or asynchronously. It compiles to TLA+ and is checked with TLC.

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
    kind: str           # "any" | "tool" | "agent" | "label"
    name: str = ""


@dataclass(frozen=True)
class Condition:
    """A conjunction of context flags, e.g. `tainted and not private`."""

    atoms: tuple[tuple[str, bool], ...] = ()     # (flag, is_positive)


@dataclass(frozen=True)
class Rule:
    line: int
    action: str         # "deny" | "approve" | "join"
    selector: Selector
    condition: Condition
    text: str


@dataclass(frozen=True)
class Assertion:
    line: int
    kind: str           # "never" | "approved" | "at-most" | "terminates" | "no-orphans"
    selector: Selector | None
    condition: Condition
    count: int
    text: str
    scope: str | None = None    # the agent the assertion is about; None means the whole system


@dataclass(frozen=True)
class Delegate:
    """`delegate Name sync|async [label ...]`: this agent may hand work to agent Name."""

    line: int
    mode: str           # "sync" | "async"
    labels: tuple[str, ...]


@dataclass
class Agent:
    name: str = ""
    line: int = 0
    tools: dict[str, tuple[str, ...]] = field(default_factory=dict)
    delegates: dict[str, Delegate] = field(default_factory=dict)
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

    def callees(self) -> list[str]:
        """Everything this agent's model may propose: its tools and its sub-agents."""
        return list(self.tools) + list(self.delegates)

    def with_label(self, label: str) -> list[str]:
        return self.tools_with(label) + [name for name, d in self.delegates.items() if label in d.labels]

    def resolve(self, selector: Selector) -> list[str]:
        if selector.kind == "any":
            return self.callees()
        if selector.kind in ("tool", "agent"):
            return [selector.name]
        return self.with_label(selector.name)


@dataclass
class System:
    """A whole Trellis file. A file without a `system` line holds exactly one
    agent and is compiled exactly as Trellis always compiled it."""

    name: str = ""
    explicit: bool = False                         # the file has a `system` line
    agents: dict[str, Agent] = field(default_factory=dict)   # in file order; the first is the entry point
    assertions: list[Assertion] = field(default_factory=list)    # every assertion, in file order
    expect: str | None = None

    @property
    def root(self) -> Agent:
        return next(iter(self.agents.values()))

    def tool_labels(self) -> dict[str, tuple[str, ...]]:
        merged: dict[str, tuple[str, ...]] = {}
        for agent in self.agents.values():
            merged.update(agent.tools)
        return merged

    def delegated(self) -> dict[str, tuple[str, ...]]:
        """Every agent some other agent may call, with the union of its labels."""
        result: dict[str, list[str]] = {}
        for agent in self.agents.values():
            for name, d in agent.delegates.items():
                result.setdefault(name, [])
                result[name] += [label for label in d.labels if label not in result[name]]
        return {name: tuple(labels) for name, labels in result.items()}

    def callees(self) -> list[str]:
        return list(self.tool_labels()) + [name for name in self.agents if name in self.delegated()]

    def with_label(self, label: str) -> list[str]:
        tools = [t for t, labels in self.tool_labels().items() if label in labels]
        return tools + [a for a, labels in self.delegated().items() if label in labels]

    def resolve(self, selector: Selector, scope: str | None = None) -> list[str]:
        if scope is not None:
            return self.agents[scope].resolve(selector)
        if selector.kind == "any":
            return self.callees()
        if selector.kind in ("tool", "agent"):
            return [selector.name]
        return self.with_label(selector.name)


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------

_EXPECT = re.compile(r"^#\s*EXPECT:\s*(.+?)\s*$")


def parse(source: str) -> Agent:
    """Parse a single-agent file (the original Trellis language)."""
    system = parse_system(source)
    if system.explicit:
        raise TrellisError(0, "this file declares a `system`; use parse_system")
    return system.root


def parse_system(source: str) -> System:
    lines = []
    for line_number, raw in enumerate(source.splitlines(), start=1):
        text = raw.split("#", 1)[0].strip()
        lines.append((line_number, raw, text))
    explicit = any(text.split()[0] == "system" for _, _, text in lines if text)

    system = System(explicit=explicit)
    current: Agent | None = None if explicit else Agent()
    if current is not None:
        system.agents[""] = current            # renamed once the `agent` line is seen
    pending_checks: list[tuple[int, Selector, str | None]] = []   # (line, selector, scope agent)
    joins: list[tuple[str, Rule]] = []

    def number(word: str, line: int, what: str, minimum: int) -> int:
        if not word.isdigit() or int(word) < minimum:
            raise TrellisError(line, f"{what} must be a whole number >= {minimum}, got `{word}`")
        return int(word)

    def scope_name() -> str | None:
        return current.name if current is not None else None

    def selector(word: str, line: int) -> Selector:
        if word == "any":
            result = Selector("any")
        elif word.startswith("@") and IDENT.match(word[1:]):
            result = Selector("label", word[1:])
        elif IDENT.match(word):
            result = Selector("tool", word)
        elif explicit and MODULE_NAME.match(word):
            result = Selector("agent", word)
        else:
            what = "a tool name, an Agent name, @label or `any`" if explicit else "a tool name, @label or `any`"
            raise TrellisError(line, f"expected {what}, got `{word}`")
        pending_checks.append((line, result, id(current) if current is not None else None))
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

    def need_agent(line: int, keyword: str) -> Agent:
        if current is None:
            raise TrellisError(line, f"`{keyword}` belongs to an agent: put it after an `agent Name` line")
        return current

    tool_labels: dict[str, tuple[str, tuple[str, ...]]] = {}     # tool -> (first agent, labels)

    for line_number, raw, text in lines:
        expect = _EXPECT.match(raw.strip())
        if expect:
            system.expect = " ".join(expect.group(1).split())
        if not text:
            continue
        words = text.split()
        keyword, args = words[0], words[1:]

        if keyword == "system":
            if system.name:
                raise TrellisError(line_number, "only one `system` line is allowed")
            if current is not None:
                raise TrellisError(line_number, "`system Name` must come before the first `agent`")
            if len(args) != 1 or not MODULE_NAME.match(args[0]):
                raise TrellisError(line_number, "usage: system Name   (letters and digits, starting with a capital)")
            system.name = args[0]

        elif keyword == "agent":
            if len(args) != 1 or not MODULE_NAME.match(args[0]):
                raise TrellisError(line_number, "usage: agent Name   (letters and digits, starting with a capital)")
            if not explicit:
                if current.name:
                    raise TrellisError(line_number, "only one `agent` line is allowed "
                                       "(to describe several agents, start the file with `system Name`)")
                current.name, current.line = args[0], line_number
                system.agents = {args[0]: current}
                system.name = args[0]
            else:
                if args[0] in system.agents:
                    raise TrellisError(line_number, f"agent `{args[0]}` is declared twice")
                if args[0] == system.name:
                    raise TrellisError(line_number, "an agent cannot have the same name as the system")
                current = Agent(name=args[0], line=line_number)
                system.agents[args[0]] = current

        elif keyword == "tool":
            agent = need_agent(line_number, keyword)
            if not args or not IDENT.match(args[0]) or args[0] in RESERVED_NAMES:
                raise TrellisError(line_number, "usage: tool name [label ...]   (lower-case names)")
            name = args[0]
            if name in agent.tools:
                raise TrellisError(line_number, f"tool `{name}` is declared twice")
            for label in args[1:]:
                if not IDENT.match(label) or label in RESERVED_NAMES:
                    raise TrellisError(line_number, f"`{label}` is not a valid label")
            labels = tuple(dict.fromkeys(args[1:]))
            if name in tool_labels:
                first, known = tool_labels[name]
                if not labels:
                    labels = known          # `tool send_email` reuses the labels given earlier
                elif set(labels) != set(known):
                    raise TrellisError(line_number, f"tool `{name}` was declared by {first} with labels "
                                       f"`{' '.join(known) or '(none)'}`; a tool has the same labels everywhere "
                                       "(repeat them, or give none to reuse them)")
                labels = known
            else:
                tool_labels[name] = (agent.name, labels)
            agent.tools[name] = labels

        elif keyword == "delegate":
            agent = need_agent(line_number, keyword)
            if not explicit:
                raise TrellisError(line_number, "`delegate` needs several agents: start the file with `system Name`")
            if len(args) < 2 or not MODULE_NAME.match(args[0]) or args[1] not in ("sync", "async"):
                raise TrellisError(line_number, "usage: delegate AgentName sync|async [label ...]")
            if args[0] in agent.delegates:
                raise TrellisError(line_number, f"`{args[0]}` is already a delegate of {agent.name}")
            for label in args[2:]:
                if not IDENT.match(label) or label in RESERVED_NAMES:
                    raise TrellisError(line_number, f"`{label}` is not a valid label")
                if label in BUILTIN_LABELS:
                    raise TrellisError(line_number, f"a sub-agent cannot be labelled `{label}`: what it "
                                       "puts into the caller's context is worked out from its own tools")
            agent.delegates[args[0]] = Delegate(line_number, args[1], tuple(dict.fromkeys(args[2:])))

        elif keyword == "limit":
            agent = need_agent(line_number, keyword)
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
            agent = need_agent(line_number, keyword)
            actions = ("deny", "approve", "join") if explicit else ("deny", "approve")
            if len(args) < 2 or args[0] not in actions:
                raise TrellisError(line_number, "usage: rule deny|approve <selector> [when <condition>]"
                                   + (" | rule join <selector>" if explicit else ""))
            if args[0] == "join" and len(args) != 2:
                raise TrellisError(line_number, "usage: rule join <selector>   (no `when`)")
            rule = Rule(line_number, args[0], selector(args[1], line_number), condition(args[2:], line_number), text)
            agent.rules.append(rule)
            if rule.action == "join":
                joins.append((agent.name, rule))

        elif keyword == "assert":
            kind = args[0] if args else ""
            scope = scope_name() if explicit else None
            if kind in ("terminates", "no-orphans") and len(args) == 1:
                if kind == "no-orphans" and not explicit:
                    raise TrellisError(line_number, "`assert no-orphans` is about sub-agents: start the file "
                                       "with `system Name`")
                item = Assertion(line_number, kind, None, Condition(), 0, text, scope)
            elif kind == "never" and len(args) >= 2:
                item = Assertion(line_number, kind, selector(args[1], line_number),
                                 condition(args[2:], line_number), 0, text, scope)
            elif kind == "approved" and len(args) == 2:
                item = Assertion(line_number, kind, selector(args[1], line_number), Condition(), 0, text, scope)
            elif kind == "at-most" and len(args) == 3:
                count = number(args[1], line_number, "the count", 0)
                item = Assertion(line_number, kind, selector(args[2], line_number), Condition(), count, text, scope)
            else:
                raise TrellisError(line_number,
                                   "usage: assert never <selector> [when <condition>] | assert approved <selector> "
                                   "| assert at-most N <selector> | assert terminates"
                                   + (" | assert no-orphans" if explicit else ""))
            system.assertions.append(item)
            if current is not None:
                current.assertions.append(item)

        else:
            known = "system, agent, tool, delegate, limit, rule or assert" if explicit \
                else "agent, tool, limit, rule or assert"
            raise TrellisError(line_number, f"unknown keyword `{keyword}` (expected {known})")

    if not explicit:
        agent = system.root
        if not agent.name:
            raise TrellisError(0, "missing `agent Name` line")
        agent.expect = system.expect
    elif not system.name:
        raise TrellisError(0, "missing `system Name` line")
    if not system.agents:
        raise TrellisError(0, "declare at least one `agent`")
    for agent in system.agents.values():
        if not agent.callees():
            if not explicit:
                raise TrellisError(0, "declare at least one tool")
            raise TrellisError(agent.line, f"agent {agent.name}: declare at least one tool or delegate")
    if not system.assertions:
        raise TrellisError(0, "nothing to check: add at least one `assert`")

    # Delegation graph: every delegate exists, nobody calls the entry point or
    # itself, there are no cycles (one instance per agent keeps the model
    # finite), and every agent can actually be reached.
    root = system.root.name
    for agent in system.agents.values():
        for name, d in agent.delegates.items():
            if name not in system.agents:
                raise TrellisError(d.line, f"unknown agent `{name}`")
            if name == agent.name:
                raise TrellisError(d.line, f"{agent.name} cannot delegate to itself")
            if name == root:
                raise TrellisError(d.line, f"{root} is the entry point (the first agent) and cannot be delegated to")
    visiting: list[str] = []

    def visit(name: str) -> None:
        if name in visiting:
            cycle = " -> ".join(visiting[visiting.index(name):] + [name])
            raise TrellisError(system.agents[name].line, f"delegation cycle: {cycle} (recursion is not supported)")
        visiting.append(name)
        for child in system.agents[name].delegates:
            visit(child)
        visiting.pop()

    visit(root)
    reachable = {root}
    frontier = [root]
    while frontier:
        for child in system.agents[frontier.pop()].delegates:
            if child not in reachable:
                reachable.add(child)
                frontier.append(child)
    for agent in system.agents.values():
        if agent.name not in reachable:
            raise TrellisError(agent.line, f"agent {agent.name} is never delegated to "
                               f"(the entry point is {root}, the first agent in the file)")

    by_id = {id(agent): agent for agent in system.agents.values()}
    for line_number, item, owner in pending_checks:
        agent = by_id.get(owner) if owner is not None else None
        where = f" in {agent.name}" if agent is not None and explicit else ""
        if item.kind == "tool":
            known = agent.tools if agent is not None else system.tool_labels()
            if item.name not in known:
                raise TrellisError(line_number, f"unknown tool `{item.name}`{where}")
        elif item.kind == "agent":
            known = agent.delegates if agent is not None else system.delegated()
            if item.name not in known:
                hint = f" (add `delegate {item.name} sync|async`)" if agent is not None else ""
                raise TrellisError(line_number, f"`{item.name}` is not a delegate{where}{hint}")
        elif item.kind == "label":
            found = agent.with_label(item.name) if agent is not None else system.with_label(item.name)
            if not found:
                raise TrellisError(line_number, f"nothing{where} has the label `{item.name}`")
    for owner, rule in joins:
        agent = system.agents[owner]
        for name in agent.resolve(rule.selector):
            if name not in agent.delegates or agent.delegates[name].mode != "async":
                raise TrellisError(rule.line, f"`rule join` selects `{name}`, which is not an async delegate "
                                   f"of {owner}")
    return system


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
# Code generation for systems of agents
# ---------------------------------------------------------------------------
#
# A `system` file compiles to one module in which every agent runs the same
# loop as a single-agent file (think -> gate -> await -> exec), indexed by
# agent name, plus delegation:
#
#   - Delegating is a call like any other: the model proposes the sub-agent,
#     and the caller's rules, limits and human gate apply to it.
#   - The sub-agent starts with the caller's context (whatever the caller
#     knows can end up in the brief it writes) and, when the caller takes its
#     result, the caller's context gains the sub-agent's (whatever the
#     sub-agent saw can end up in its report).
#   - sync: the caller waits until the sub-agent finishes or is stopped.
#     async: the caller carries on and may collect the result later, or never.
#   - One instance per agent: a delegation to an agent that is still busy is
#     refused by the harness. Delegation graphs are acyclic.

_PER_AGENT = ("phase", "pending", "approved", "attempt", "applied", "steps", "tainted", "private",
              "calls", "caller")
_SYSTEM_VARS = _PER_AGENT + ("effects", "log")
_QUIET = '{"idle", "done", "stopped"}'
_ENDED = '{"done", "stopped"}'


def _cases(name: str, params: str, arms: list[tuple[str, str]], other: str) -> list[str]:
    """`Name(params) == CASE cond -> value [] ... [] OTHER -> other` (or just `other`)."""
    if not arms:
        return [f"{name}({params}) == {other}"]
    lines = [f"{name}({params}) =="]
    for index, (cond, value) in enumerate(arms):
        lines.append(f"    {'CASE' if index == 0 else '  []'} {cond} -> {value}")
    lines.append(f"      [] OTHER -> {other}")
    return lines


def _ex(var: str, updates: list[tuple[str, str]]) -> str:
    return f"{var}' = [{var} EXCEPT " + ", ".join(f"![{key}] = {value}" for key, value in updates) + "]"


def _unchanged(changed: set[str]) -> str:
    rest = [var for var in _SYSTEM_VARS if var not in changed]
    return f"UNCHANGED <<{', '.join(rest)}>>" if rest else "TRUE"


def _system_forbidden(item: Assertion, system: System) -> str | None:
    scope = f'e.agent = "{item.scope}" /\\ ' if item.scope else ""
    sel = _system_selector_tla(item.selector, system, item.scope) if item.selector else ""
    if item.kind == "never":
        clause = f"{scope}e.tool \\in {sel}"
        if item.condition.atoms:
            clause += " /\\ " + _condition_tla(item.condition, prefix="e.")
        return clause
    if item.kind == "approved":
        return f"{scope}e.tool \\in {sel} /\\ ~e.approved"
    return None


def _system_selector_tla(selector: Selector, system: System, scope: str | None) -> str:
    if selector.kind == "any":
        return _set(system.resolve(selector, scope))
    if selector.kind in ("tool", "agent"):
        return _set([selector.name])
    if scope is None:
        return _label_set(selector.name)
    return _set(system.resolve(selector, scope))


def _system_condition(condition: Condition, agent: str = "a") -> str:
    return " /\\ ".join(("" if positive else "~") + f"{flag}[{agent}]" for flag, positive in condition.atoms)


def _system_assertion_tla(index: int, item: Assertion, system: System) -> list[str]:
    name = f"Assert{index}"
    who = f"   (scope: {item.scope})" if item.scope else "   (scope: the whole system)"
    header = f"\\* line {item.line}: {item.text}{who}"
    if item.kind == "terminates":
        if item.scope:
            body = f'[](~Quiet("{item.scope}") => <>Quiet("{item.scope}"))'
        else:
            body = "<>(\\A a \\in Agents : Quiet(a))"
    elif item.kind == "no-orphans":
        parents = f'{{"{item.scope}"}}' if item.scope else "Agents"
        body = f"\\A a \\in {parents} : \\A b \\in Agents : phase[a] \\in {_ENDED} => caller[b] /= a"
    elif item.kind in ("never", "approved"):
        body = f"\\A e \\in log : ~({_system_forbidden(item, system)})"
    else:
        key = f'"{item.scope}"' if item.scope else '"*"'
        body = f"\\A t \\in {_system_selector_tla(item.selector, system, item.scope)} : effects[<<{key}, t>>] <= {item.count}"
    return [header, f"{name} == {body}", ""]


def generate_system_tla(system: System, source_name: str, only: int | None = None) -> str:
    checked = [(index, item) for index, item in enumerate(system.assertions, start=1)
               if only is None or only == index]
    agents = list(system.agents.values())
    names = [agent.name for agent in agents]
    tools = list(system.tool_labels())
    delegated = system.delegated()

    counter_keys: list[tuple[str, str]] = []
    for _, item in checked:
        if item.kind == "at-most":
            for callee in system.resolve(item.selector, item.scope):
                key = (item.scope or "*", callee)
                if key not in counter_keys:
                    counter_keys.append(key)
    forbidden = [(item, clause) for _, item in checked if (clause := _system_forbidden(item, system))]
    effect_cap = 1 + max([item.count for item in system.assertions if item.kind == "at-most"], default=0)

    labels = sorted({label for labels in system.tool_labels().values() for label in labels}
                    | {label for labels in delegated.values() for label in labels} | set(BUILTIN_LABELS))
    sync = [(a.name, b) for a in agents for b, d in a.delegates.items() if d.mode == "sync"]
    asyn = [(a.name, b) for a in agents for b, d in a.delegates.items() if d.mode == "async"]

    out: list[str] = []
    emit = out.append
    dashes = "-" * max(4, (77 - len(system.name) - 8) // 2)
    emit(f"{dashes} MODULE {system.name} {dashes}")
    emit(f"\\* Generated by Trellis from {source_name}.")
    emit("\\* Do not edit: change the .trellis file and compile again.")
    emit("\\*")
    emit("\\* The model in one paragraph: every agent runs the same loop. Its LLM may")
    emit("\\* propose ANY of its tools or sub-agents at ANY time; its harness decides from")
    emit("\\* that agent's rules whether to block the call, ask a human, or run it. A tool")
    emit("\\* call can time out and be retried, and a timeout does not tell the harness")
    emit("\\* whether the tool did its work. A sub-agent starts with its caller's context")
    emit("\\* and hands its own context back with its result. A sync caller waits for the")
    emit("\\* result; an async caller carries on and may collect it later - or never.")
    emit("EXTENDS Naturals")
    emit("")
    emit("\\* ---- Agents, tools and labels ---------------------------------------------")
    emit(f"Agents == {_set(names)}")
    emit(f'Root == "{system.root.name}"          \\* the entry point: the first agent in the file')
    emit(f"Tools == {_set(tools)}")
    emit("Callables == Tools \\cup Agents")
    for label in labels:
        emit(f"{_label_set(label)} == {_set(system.with_label(label))}")
    emit('NoCall == "none"')
    emit('NoAgent == "nobody"')
    emit("")
    out.extend(_cases("Can", "a", [(f'a = "{a.name}"', _set(a.callees())) for a in agents], "{}"))
    emit(f"Sync == {{{', '.join(f'<<{chr(34)}{a}{chr(34)}, {chr(34)}{b}{chr(34)}>>' for a, b in sync)}}}")
    emit(f"Async == {{{', '.join(f'<<{chr(34)}{a}{chr(34)}, {chr(34)}{b}{chr(34)}>>' for a, b in asyn)}}}")
    emit("")
    emit("\\* ---- Limits (per run of an agent; 0 means no limit) ------------------------")
    out.extend(_cases("MaxSteps", "a", [(f'a = "{a.name}"', str(a.max_steps)) for a in agents if a.max_steps], "0"))
    out.extend(_cases("MaxRetries", "a", [(f'a = "{a.name}"', str(a.max_retries)) for a in agents
                                          if a.max_retries], "0"))
    arms = []
    for agent in agents:
        limits: dict[str, int] = {}
        for selector, limit, _ in agent.call_limits:
            for callee in agent.resolve(selector):
                limits[callee] = min(limit, limits.get(callee, limit))
        arms += [(f'a = "{agent.name}" /\\ t = "{callee}"', str(limit)) for callee, limit in limits.items()]
    out.extend(_cases("CallLimit", "a, t", arms, "0"))
    emit(f"EffectCap == {effect_cap}          \\* effect counters saturate here (keeps the model finite)")
    emit("")
    emit("Min(x, y) == IF x < y THEN x ELSE y")
    emit("Zero == [t \\in Callables |-> 0]")
    emit("")
    emit("\\* ---- What is worth remembering ----------------------------------------------")
    emit("\\* Effects are counted per (scope, callee) only where an `at-most` assertion")
    emit('\\* asks; scope "*" counts every agent. The log keeps only forbidden effects.')
    keys = ", ".join(f'<<"{scope}", "{callee}">>' for scope, callee in counter_keys)
    emit(f"CounterKeys == {{{keys}}}")
    emit("")
    if forbidden:
        emit("Forbidden(e) ==")
        for item, clause in forbidden:
            emit(f"    \\/ {clause:<60} \\* line {item.line}")
    else:
        emit("Forbidden(e) == FALSE")
    emit("")
    emit("VARIABLES")
    emit('    phase,      \\* phase[a]: "idle", "think", "gate", "await", "exec", "wait", "done", "stopped"')
    emit("    pending,    \\* pending[a]: the tool or sub-agent a has proposed (or is waiting for)")
    emit("    approved,   \\* approved[a]: a human approved a's pending call")
    emit("    attempt,    \\* attempt[a]: retries used by a's pending tool call")
    emit("    applied,    \\* applied[a]: a's pending tool call has done its work at least once")
    emit("    steps,      \\* steps[a]: proposals made by a in this run (only if a has a step limit)")
    emit("    tainted,    \\* tainted[a]: untrusted content is in a's context")
    emit("    private,    \\* private[a]: private data is in a's context")
    emit("    calls,      \\* calls[a][t]: calls of t that a's harness let through (limited ones only)")
    emit("    caller,     \\* caller[b]: the agent whose result b's run is, or NoAgent")
    emit("    effects,    \\* effects[<<scope, t>>]: times t did its work (CounterKeys only)")
    emit("    log         \\* the forbidden effects that happened: who, what, in which context,")
    emit("                \\* and whether a human approved it")
    emit("")
    emit(f"vars == <<{', '.join(_SYSTEM_VARS)}>>")
    emit("")
    emit("LogEntry == [agent : Agents, tool : Callables, tainted : BOOLEAN, private : BOOLEAN,")
    emit("             approved : BOOLEAN]")
    emit("")
    emit("TypeOK ==")
    emit('    /\\ phase \\in [Agents -> {"idle", "think", "gate", "await", "exec", "wait", "done", "stopped"}]')
    emit("    /\\ pending \\in [Agents -> Callables \\cup {NoCall}]")
    emit("    /\\ approved \\in [Agents -> BOOLEAN]")
    emit("    /\\ attempt \\in [Agents -> Nat]")
    emit("    /\\ applied \\in [Agents -> BOOLEAN]")
    emit("    /\\ steps \\in [Agents -> Nat]")
    emit("    /\\ tainted \\in [Agents -> BOOLEAN]")
    emit("    /\\ private \\in [Agents -> BOOLEAN]")
    emit("    /\\ calls \\in [Agents -> [Callables -> Nat]]")
    emit("    /\\ caller \\in [Agents -> Agents \\cup {NoAgent}]")
    emit("    /\\ effects \\in [CounterKeys -> 0..EffectCap]")
    emit("    /\\ log \\subseteq LogEntry")
    emit("")
    emit("\\* ---- Policy (each agent's `rule` and `limit calls` lines) ------------------")

    def rules(kind: str, name: str, param: str) -> None:
        clauses = []
        for agent in agents:
            for rule in agent.rules:
                if rule.action != kind:
                    continue
                clause = f'a = "{agent.name}" /\\ {param} \\in {_set(agent.resolve(rule.selector))}'
                if rule.condition.atoms:
                    clause += " /\\ " + _system_condition(rule.condition)
                clauses.append(f"    \\/ {clause:<60} \\* line {rule.line}")
        out.extend([f"{name}(a, {param}) =="] + clauses if clauses else [f"{name}(a, {param}) == FALSE"])
        emit("")

    rules("deny", "Denied", "t")
    rules("approve", "NeedsApproval", "t")
    emit("\\* `rule join`: the harness does not let a finish while b's result is outstanding.")
    rules("join", "Joined", "b")
    emit("OverLimit(a, t) == CallLimit(a, t) > 0 /\\ calls[a][t] >= CallLimit(a, t)")
    emit("StepsLeft(a) == MaxSteps(a) = 0 \\/ steps[a] < MaxSteps(a)")
    emit("Busy(t) == t \\in Agents /\\ phase[t] /= \"idle\"     \\* one instance per agent")
    emit(f"Quiet(a) == phase[a] \\in {_QUIET}")
    emit("Outstanding(a) == \\E b \\in Agents : caller[b] = a /\\ Joined(a, b)")
    emit("")
    emit("Init ==")
    emit('    /\\ phase = [a \\in Agents |-> IF a = Root THEN "think" ELSE "idle"]')
    emit("    /\\ pending = [a \\in Agents |-> NoCall]")
    emit("    /\\ approved = [a \\in Agents |-> FALSE]")
    emit("    /\\ attempt = [a \\in Agents |-> 0]")
    emit("    /\\ applied = [a \\in Agents |-> FALSE]")
    emit("    /\\ steps = [a \\in Agents |-> 0]")
    emit("    /\\ tainted = [a \\in Agents |-> FALSE]")
    emit("    /\\ private = [a \\in Agents |-> FALSE]")
    emit("    /\\ calls = [a \\in Agents |-> Zero]")
    emit("    /\\ caller = [a \\in Agents |-> NoAgent]")
    emit("    /\\ effects = [k \\in CounterKeys |-> 0]")
    emit("    /\\ log = {}")
    emit("")
    emit("\\* A real-world effect by agent a: count it and, if it is forbidden, log it.")
    emit("Record(a, t, ok) ==")
    emit("    LET entry == [agent |-> a, tool |-> t, tainted |-> tainted[a],")
    emit("                  private |-> private[a], approved |-> ok]")
    emit('    IN  /\\ effects\' = [k \\in CounterKeys |->')
    emit('                         IF k[2] = t /\\ k[1] \\in {"*", a} THEN Min(effects[k] + 1, EffectCap)')
    emit("                                                          ELSE effects[k]]")
    emit("        /\\ log' = IF Forbidden(entry) THEN log \\cup {entry} ELSE log")
    emit("")

    def action(header: str, guards: list[str], updates: list[str], changed: set[str]) -> None:
        emit(header)
        for line in guards + updates + [_unchanged(changed)]:
            emit(f"    /\\ {line}")
        emit("")

    emit("\\* ---- The model: unconstrained ---------------------------------------------")
    action("Propose(a, t) ==", ['phase[a] = "think"', "StepsLeft(a)", "t \\in Can(a)"],
           [_ex("phase", [("a", '"gate"')]), _ex("pending", [("a", "t")]),
            "steps' = IF MaxSteps(a) > 0 THEN [steps EXCEPT ![a] = @ + 1] ELSE steps"],
           {"phase", "pending", "steps"})
    action("Finish(a) ==", ['phase[a] = "think"', "~Outstanding(a)"], [_ex("phase", [("a", '"done"')])], {"phase"})
    emit("\\* ---- The harness ----------------------------------------------------------")
    action("OutOfSteps(a) ==", ['phase[a] = "think"', "~StepsLeft(a)", "~Outstanding(a)"],
           [_ex("phase", [("a", '"stopped"')])], {"phase"})
    action("Block(a) ==", ['phase[a] = "gate"', "Denied(a, pending[a]) \\/ OverLimit(a, pending[a]) \\/ Busy(pending[a])"],
           [_ex("phase", [("a", '"think"')]), _ex("pending", [("a", "NoCall")])], {"phase", "pending"})
    passes = "~Denied(a, pending[a]) /\\ ~OverLimit(a, pending[a]) /\\ ~Busy(pending[a])"
    count = "calls' = [calls EXCEPT ![a][pending[a]] = Min(@ + 1, CallLimit(a, pending[a]))]"
    action("AllowTool(a) ==", ['phase[a] = "gate"', "pending[a] \\in Tools", passes, "~NeedsApproval(a, pending[a])"],
           [_ex("phase", [("a", '"exec"')]), count], {"phase", "calls"})
    action("AskHuman(a) ==", ['phase[a] = "gate"', passes, "NeedsApproval(a, pending[a])"],
           [_ex("phase", [("a", '"await"')])], {"phase"})
    emit("\\* Start sub-agent b for caller a. b inherits a's context; a waits (sync) or")
    emit("\\* carries on (async). Results of b's previous run that nobody collected are")
    emit("\\* disowned.")
    emit("Start(a, b, ok) ==")
    emit("    LET waits == <<a, b>> \\in Sync IN")
    for line in [
        "phase' = [phase EXCEPT ![a] = IF waits THEN \"wait\" ELSE \"think\", ![b] = \"think\"]",
        "pending' = [pending EXCEPT ![a] = IF waits THEN b ELSE NoCall]",
        _ex("approved", [("a", "FALSE")]),
        _ex("tainted", [("b", "tainted[a]")]),
        _ex("private", [("b", "private[a]")]),
        "calls' = [calls EXCEPT ![a][b] = Min(@ + 1, CallLimit(a, b))]",
        "caller' = [c \\in Agents |-> IF c = b THEN a ELSE IF caller[c] = b THEN NoAgent ELSE caller[c]]",
        "Record(a, b, ok)",
        _unchanged({"phase", "pending", "approved", "tainted", "private", "calls", "caller", "effects", "log"}),
    ]:
        emit(f"        /\\ {line}")
    emit("")
    action("Delegate(a) ==", ['phase[a] = "gate"', "pending[a] \\in Agents", passes, "~NeedsApproval(a, pending[a])"],
           ["Start(a, pending[a], FALSE)"], set(_SYSTEM_VARS))
    emit("\\* ---- The human -----------------------------------------------------------")
    action("HumanApprovesTool(a) ==", ['phase[a] = "await"', "pending[a] \\in Tools"],
           [_ex("phase", [("a", '"exec"')]), _ex("approved", [("a", "TRUE")]), count],
           {"phase", "approved", "calls"})
    action("HumanApprovesDelegate(a) ==", ['phase[a] = "await"', "pending[a] \\in Agents", "~Busy(pending[a])"],
           ["Start(a, pending[a], TRUE)"], set(_SYSTEM_VARS))
    action("HumanDenies(a) ==", ['phase[a] = "await"'],
           [_ex("phase", [("a", '"think"')]), _ex("pending", [("a", "NoCall")])], {"phase", "pending"})
    emit("\\* ---- Tools -----------------------------------------------------------------")
    emit("\\* The tool does its work, unless it is idempotent and has done it already.")
    emit("Work(a) ==")
    emit("    IF ~(pending[a] \\in IdempotentTools /\\ applied[a])")
    emit("    THEN Record(a, pending[a], approved[a])")
    emit("    ELSE UNCHANGED <<effects, log>>")
    emit("")
    back = [_ex("phase", [("a", '"think"')]), _ex("pending", [("a", "NoCall")]),
            _ex("approved", [("a", "FALSE")]), _ex("attempt", [("a", "0")]), _ex("applied", [("a", "FALSE")])]
    emit("\\* The call works and its result goes into the agent's context.")
    action("ToolSucceeds(a) ==", ['phase[a] = "exec"'],
           ["Work(a)", _ex("tainted", [("a", "@ \\/ pending[a] \\in UntrustedTools")]),
            _ex("private", [("a", "@ \\/ pending[a] \\in PrivateTools")])] + back,
           {"phase", "pending", "approved", "attempt", "applied", "tainted", "private", "effects", "log"})
    emit("\\* No reply arrives. The harness cannot tell these two apart: the reply was lost")
    emit("\\* (the work WAS done) or the request was lost (nothing happened). It retries")
    emit("\\* up to the agent's retry limit, then gives up.")
    retry = ("IF attempt[a] < MaxRetries(a)\n"
             "           THEN /\\ attempt' = [attempt EXCEPT ![a] = @ + 1]       \\* retry\n"
             "                /\\ applied' = [applied EXCEPT ![a] = did]\n"
             "                /\\ UNCHANGED <<phase, pending, approved>>\n"
             "           ELSE " + "\n                ".join("/\\ " + b for b in back) + "   \\* give up")
    for name, did, work in (("ToolReplyLost", "TRUE", "Work(a)"), ("ToolRequestLost", "applied[a]",
                                                                  "UNCHANGED <<effects, log>>")):
        emit(f"{name}(a) ==")
        emit(f"    LET did == {did} IN")
        emit(f'        /\\ phase[a] = "exec"')
        emit(f"        /\\ {work}")
        emit(f"        /\\ {retry}")
        emit(f"        /\\ UNCHANGED <<steps, tainted, private, calls, caller>>")
        emit("")
    emit("\\* ---- Sub-agent results -----------------------------------------------------")
    emit("\\* Taking b's result back into a: a's context gains b's, and b becomes idle.")
    emit("Absorb(a, b) ==")
    for line in [
        _ex("tainted", [("a", "@ \\/ tainted[b]"), ("b", "FALSE")]),
        _ex("private", [("a", "@ \\/ private[b]"), ("b", "FALSE")]),
        _ex("steps", [("b", "0")]),
        _ex("calls", [("b", "Zero")]),
        _ex("caller", [("b", "NoAgent")]),
    ]:
        emit(f"    /\\ {line}")
    emit("")
    reset = {"tainted", "private", "steps", "calls", "caller"}
    action("Return(a) ==", ['phase[a] = "wait"', f"phase[pending[a]] \\in {_ENDED}"],
           ['phase\' = [phase EXCEPT ![a] = "think", ![pending[a]] = "idle"]', _ex("pending", [("a", "NoCall")]),
            "Absorb(a, pending[a])"], reset | {"phase", "pending"})
    action("Collect(a, b) ==", ['phase[a] = "think"', "<<a, b>> \\in Async", "caller[b] = a",
                                f"phase[b] \\in {_ENDED}"],
           [_ex("phase", [("b", '"idle"')]), "Absorb(a, b)"], reset | {"phase"})
    emit("\\* The result of a run whose caller has moved on is thrown away.")
    action("Discard(b) ==", ["b /= Root", "caller[b] = NoAgent", f"phase[b] \\in {_ENDED}"],
           [_ex("phase", [("b", '"idle"')]), _ex("tainted", [("b", "FALSE")]), _ex("private", [("b", "FALSE")]),
            _ex("steps", [("b", "0")]), _ex("calls", [("b", "Zero")])],
           {"phase", "tainted", "private", "steps", "calls"})
    emit("\\* Once every agent is idle or finished nothing changes (this keeps TLC from")
    emit("\\* reporting the end of a run as a deadlock).")
    emit("Ended == (\\A a \\in Agents : Quiet(a)) /\\ UNCHANGED vars")
    emit("")
    emit("Step(a) ==")
    for part in ["\\E t \\in Can(a) : Propose(a, t)", "Finish(a)", "OutOfSteps(a)", "Block(a)", "AllowTool(a)",
                 "Delegate(a)", "AskHuman(a)", "HumanApprovesTool(a)", "HumanApprovesDelegate(a)",
                 "HumanDenies(a)", "ToolSucceeds(a)", "ToolReplyLost(a)", "ToolRequestLost(a)", "Return(a)",
                 "\\E b \\in Agents : Collect(a, b)"]:
        emit(f"    \\/ {part}")
    emit("")
    emit("Next == (\\E a \\in Agents : Step(a)) \\/ (\\E b \\in Agents : Discard(b)) \\/ Ended")
    emit("")
    emit("\\* Fairness, per agent: no agent's model, harness, human or tools hang for")
    emit("\\* ever, and no agent is starved by the others. Nothing is assumed about WHAT")
    emit("\\* any of them decide.")
    emit("Spec == /\\ Init /\\ [][Next]_vars")
    emit("        /\\ \\A a \\in Agents : WF_vars(Step(a))")
    emit("        /\\ WF_vars(\\E b \\in Agents : Discard(b))")
    emit("")
    emit("-----------------------------------------------------------------------------")
    emit("\\* ---- Assertions -----------------------------------------------------------")
    for index, item in checked:
        out.extend(_system_assertion_tla(index, item, system))
    emit("=============================================================================")
    return "\n".join(out) + "\n"


def generate_system_cfg(system: System, only: int | None = None) -> str:
    lines = ["\\* Generated by Trellis. Do not edit.", "SPECIFICATION Spec"]
    if only is None:
        lines.append("INVARIANT TypeOK")
    for index, item in enumerate(system.assertions, start=1):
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


def _tlc_record(value: str) -> dict[str, str]:
    """Split a TLC record such as `[A |-> "x", B |-> [c |-> 1]]` into {"A": '"x"', ...}."""
    value = value.strip()
    if not (value.startswith("[") and value.endswith("]")):
        return {}
    fields, depth, start, quoted = [], 0, 1, False
    body = value[1:-1].replace("|->", "\x00")      # its `>` is not a bracket
    for i, ch in enumerate(body):
        if ch == '"':
            quoted = not quoted
        elif quoted:
            continue
        elif ch in "[(<{":
            depth += 1
        elif ch in "])>}":
            depth -= 1
        elif ch == "," and depth == 0:
            fields.append(body[start - 1:i])
            start = i + 2
    fields.append(body[start - 1:])
    result = {}
    for item in fields:
        key, _, rest = item.partition("\x00")
        result[key.strip()] = rest.strip().replace("\x00", "|->")
    return result


def describe_system_step(action: str, before: dict[str, dict[str, str]], after: dict[str, dict[str, str]],
                         system: System, idempotent: set[str]) -> list[str]:
    agents = list(system.agents)

    def get(state: dict[str, dict[str, str]], var: str, agent: str) -> str:
        return state.get(var, {}).get(agent, "").strip('"')

    def gained(agent: str, start: dict[str, dict[str, str]] | None = None) -> list[str]:
        start = before if start is None else start
        return [flag.upper() for flag in CONTEXT_FLAGS
                if get(start, flag, agent) != "TRUE" and get(after, flag, agent) == "TRUE"]

    def context_note(agent: str) -> str:
        flags = gained(agent)
        return f"   [{agent}'s context is now {' and '.join(flags)}]" if flags else ""

    def mode(parent: str, child: str) -> str:
        return system.agents[parent].delegates[child].mode

    def started() -> tuple[str, str]:
        child = next(a for a in agents if get(before, "phase", a) == "idle" and get(after, "phase", a) == "think")
        return get(after, "caller", child), child

    def start_text(parent: str, child: str) -> str:
        how = f"{parent} waits for it" if mode(parent, child) == "sync" else f"{parent} carries on without waiting"
        inherited = [flag.upper() for flag in CONTEXT_FLAGS if get(after, flag, child) == "TRUE"]
        brief = f"   [{child} starts with {parent}'s context: {' and '.join(inherited)}]" if inherited else ""
        return f"({mode(parent, child)}: {how}){brief}"

    changed = [a for a in agents if any(get(before, var, a) != get(after, var, a) for var in _PER_AGENT)]
    actor = changed[0] if changed else agents[0]
    if action in ("Delegate", "HumanApprovesDelegate"):
        actor, child = started()
        if action == "Delegate":
            return [f"[{actor}] harness starts {child} without asking anyone {start_text(actor, child)}"]
        return [f"[{actor}] human approves; harness starts {child} {start_text(actor, child)}"]
    if action == "Return":
        actor = next(a for a in agents if get(before, "phase", a) == "wait" and get(after, "phase", a) == "think")
        child = get(before, "pending", actor)
        return [f"[{actor}] gets {child}'s result and carries on{context_note(actor)}"]
    if action in ("Collect", "Discard"):
        child = next(a for a in agents if get(before, "phase", a) in ("done", "stopped")
                     and get(after, "phase", a) == "idle")
        if action == "Discard":
            return [f"[{child}] harness throws {child}'s result away: nobody is waiting for it any more"]
        actor = get(before, "caller", child)
        return [f"[{actor}] collects {child}'s result{context_note(actor)}"]

    tool = get(after if action == "Propose" else before, "pending", actor)
    say = f"[{actor}] "
    if action == "Propose":
        what = f"handing the task to {tool}" if tool in system.agents else tool
        return [say + f"model proposes {what}"]
    if action in ("Finish", "OutOfSteps"):
        text = "model says it is finished" if action == "Finish" else "harness stops the run: step limit reached"
        caller = get(before, "caller", actor)
        running = [a for a in agents if get(before, "caller", a) == actor
                   and get(before, "phase", a) not in ("idle", "done", "stopped")]
        if running:
            text += f" - while {', '.join(running)} is still running"
        if caller not in ("", "nobody"):
            text += f" (its result is now ready for {caller})"
        return [say + text]
    if action == "Block":
        busy = tool in system.agents and get(before, "phase", tool) != "idle"
        return [say + f"harness BLOCKS {tool}" + (f" ({tool} is busy with another run)" if busy else "")]
    if action == "AllowTool":
        return [say + f"harness allows {tool} without asking anyone"]
    if action == "AskHuman":
        return [say + f"harness asks a human about {tool}"]
    if action == "HumanApprovesTool":
        return [say + f"human approves {tool}"]
    if action == "HumanDenies":
        return [say + f"human denies {tool}"]
    repeat = get(before, "applied", actor) == "TRUE" and tool in idempotent
    if action == "ToolSucceeds":
        work = "returns (idempotent: the work is not repeated)" if repeat else (
            "does its work AGAIN and returns" if get(before, "applied", actor) == "TRUE" else "does its work and returns")
        return [say + f"{tool} {work}{context_note(actor)}"]
    if action in ("ToolReplyLost", "ToolRequestLost"):
        if action == "ToolRequestLost":
            work = "no reply"
        elif repeat:
            work = "the reply was lost; idempotent, so the work was not repeated"
        else:
            work = "did its work but the reply was lost"
        nxt = "harness retries" if get(after, "phase", actor) == "exec" else "harness gives up"
        return [say + f"{tool} times out ({work}); {nxt}"]
    return [say + action]


def explain_system(output: str, system: System, idempotent: set[str]) -> list[str]:
    raw, remark = parse_trace(output)
    states = [(action, {var: _tlc_record(value) for var, value in state.items()}) for action, state in raw]
    lines = []
    for index in range(1, len(states)):
        action, after = states[index]
        for text in describe_system_step(action, states[index - 1][1], after, system, idempotent):
            lines.append(f"{index:>4}. {text}")
    if remark:
        lines.append(f"      {remark}")
    return lines


def explain(output: str, idempotent: set[str]) -> list[str]:
    states, remark = parse_trace(output)
    lines = []
    for index in range(1, len(states)):
        action, after = states[index]
        lines.append(f"{index:>4}. {describe_step(action, states[index - 1][1], after, idempotent)}")
    if remark:
        lines.append(f"      {remark}")
    return lines


def as_system(agent: Agent) -> System:
    """Lift a single-agent program into a one-agent system: the same program,
    compiled by the multi-agent generator. Used to test that the multi-agent
    semantics is a conservative extension of the single-agent one."""
    scoped = [Assertion(a.line, a.kind, a.selector, a.condition, a.count, a.text, agent.name)
              for a in agent.assertions]
    lifted = Agent(**{**agent.__dict__, "assertions": scoped})
    return System(name=agent.name, explicit=True, agents={agent.name: lifted}, assertions=scoped,
                  expect=agent.expect)


def generate(system: System, source_name: str, only: int | None = None) -> tuple[str, str]:
    """The (module, config) text for a program, by whichever generator fits it."""
    if system.explicit:
        return generate_system_tla(system, source_name, only), generate_system_cfg(system, only)
    return generate_tla(system.root, source_name, only), generate_cfg(system.root, only)


def check(system: System, source: Path, keep: Path | None) -> list[tuple[Assertion, bool, list[str]]]:
    """Check each assertion on its own: every failure gets a trace, and each
    run explores the smallest model that can answer its question."""
    results = []
    idempotent = {t for t, labels in system.tool_labels().items() if "idempotent" in labels}
    with tempfile.TemporaryDirectory(prefix="trellis-") as scratch:
        for index, item in enumerate(system.assertions, start=1):
            # A model per assertion, recording only what that assertion asks about.
            workdir = (keep or Path(scratch)) / f"assert{index}"
            workdir.mkdir(parents=True, exist_ok=True)
            tla, cfg_text = generate(system, source.name, only=index)
            spec = workdir / f"{system.name}.tla"
            spec.write_text(tla, encoding="utf-8")
            cfg = workdir / f"{system.name}.cfg"
            cfg.write_text(cfg_text, encoding="utf-8")
            outcome, output = run_tlc(Model(spec=spec, cfg=cfg))
            if outcome == "pass":
                results.append((item, True, []))
            elif outcome in (f"invariant Assert{index}", "liveness"):
                trace = explain_system(output, system, idempotent) if system.explicit else explain(output, idempotent)
                results.append((item, False, trace))
            else:
                raise ToolError(f"TLC failed unexpectedly on assertion {index} ({outcome}):\n{output}")
    return results


# ---------------------------------------------------------------------------
# Command line
# ---------------------------------------------------------------------------

def load(path: Path) -> System:
    try:
        return parse_system(path.read_text(encoding="utf-8"))
    except TrellisError as err:
        raise SystemExit(f"{path}: {err}") from None
    except OSError as err:
        raise SystemExit(f"{path}: {err.strerror}") from None


def cmd_compile(args: argparse.Namespace) -> int:
    system = load(args.file)
    outdir = args.out or args.file.resolve().parent / "generated"
    tla, cfg = generate(system, args.file.name)
    files = {outdir / f"{system.name}.tla": tla, outdir / f"{system.name}.cfg": cfg}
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
    system = load(args.file)
    if args.engine == "system" and not system.explicit:
        system = as_system(system.root)
    try:
        results = check(system, args.file, args.keep)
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
        expected = system.expect or "pass"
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
    check_parser.add_argument("--engine", choices=("auto", "system"), default="auto",
                              help=argparse.SUPPRESS)   # `system`: check a single-agent file as a one-agent system
    check_parser.set_defaults(run=cmd_check)

    args = parser.parse_args()
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
