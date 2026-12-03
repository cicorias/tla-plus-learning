"""Tests for the Trellis front end, and for the claim that the multi-agent
semantics is a conservative extension of the single-agent one.

    python3 -m unittest discover trellis/tests          (from the repository root)

The parser tests need nothing but Python. The equivalence tests run TLC and
are skipped when tla2tools.jar cannot be found.
"""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
TRELLIS = HERE.parent / "trellis.py"
REPO = HERE.parent.parent
sys.path.insert(0, str(HERE.parent))

import trellis  # noqa: E402
from tlatools import ToolError, find_jar  # noqa: E402

SYSTEM = """
system Desk
assert terminates
agent Boss
tool read_email untrusted
delegate Worker {mode}
agent Worker
tool send_email external
"""


def error(source: str) -> str:
    try:
        trellis.parse_system(source)
    except trellis.TrellisError as err:
        return str(err)
    raise AssertionError("expected a TrellisError")


class ParserTests(unittest.TestCase):
    def test_single_agent_file_is_unchanged(self):
        system = trellis.load(HERE.parent / "examples" / "refund_bot.trellis")
        self.assertFalse(system.explicit)
        self.assertEqual(system.name, "RefundBot")
        self.assertTrue(all(a.scope is None for a in system.assertions))

    def test_system_structure(self):
        system = trellis.parse_system(SYSTEM.format(mode="async"))
        self.assertTrue(system.explicit)
        self.assertEqual(system.root.name, "Boss")
        self.assertEqual(system.root.delegates["Worker"].mode, "async")
        self.assertEqual(system.callees(), ["read_email", "send_email", "Worker"])

    def test_assertion_scope_follows_position(self):
        system = trellis.parse_system(SYSTEM.format(mode="sync") + "assert never send_email when tainted\n")
        self.assertEqual([a.scope for a in system.assertions], [None, "Worker"])

    def test_agent_selectors(self):
        system = trellis.parse_system(SYSTEM.format(mode="async") + "")
        self.assertEqual(system.resolve(trellis.Selector("any"), "Boss"), ["read_email", "Worker"])

    def test_tool_labels_are_shared(self):
        source = SYSTEM.format(mode="sync") + "tool read_email\n"
        system = trellis.parse_system(source)
        self.assertEqual(system.agents["Worker"].tools["read_email"], ("untrusted",))
        self.assertIn("same labels", error(SYSTEM.format(mode="sync") + "tool read_email private\n"))

    def test_errors(self):
        cases = {
            "delegation cycle": SYSTEM.format(mode="sync") + "delegate Helper sync\nagent Helper\n"
                                "tool x\ndelegate Worker sync\n",
            "never delegated to": SYSTEM.format(mode="sync") + "agent Stray\ntool x\n",
            "entry point": SYSTEM.format(mode="sync") + "delegate Boss sync\n",
            "not an async delegate": SYSTEM.format(mode="sync").replace("delegate Worker sync",
                                                                         "delegate Worker sync\nrule join Worker"),
            "cannot be labelled": SYSTEM.format(mode="sync tainting").replace("tainting", "untrusted"),
            "is not a delegate": SYSTEM.format(mode="sync") + "rule approve Boss\n",
            "unknown agent": SYSTEM.format(mode="sync").replace("delegate Worker sync",
                                                                 "delegate Worker sync\ndelegate Ghost async"),
            "start the file with `system Name`": "agent A\ntool x\ndelegate B sync\nassert terminates\n",
            "only one `agent` line": "agent A\ntool x\nagent B\nassert terminates\n",
            "belongs to an agent": "system S\ntool x\nagent A\ntool y\nassert terminates\n",
        }
        for expected, source in cases.items():
            with self.subTest(expected):
                self.assertIn(expected, error(source))

    def test_generated_module_mentions_every_agent(self):
        system = trellis.parse_system(SYSTEM.format(mode="async"))
        tla, cfg = trellis.generate(system, "desk.trellis")
        self.assertIn('Agents == {"Boss", "Worker"}', tla)
        self.assertIn('Async == {<<"Boss", "Worker">>}', tla)
        self.assertIn("PROPERTY Assert1", cfg)


def _have_tlc() -> bool:
    try:
        find_jar()
        return True
    except ToolError:
        return False


@unittest.skipUnless(_have_tlc(), "tla2tools.jar not found")
class ConservativeExtensionTests(unittest.TestCase):
    """Every single-agent program, checked as a one-agent system, must give the
    verdict its `# EXPECT:` line records for the single-agent semantics."""

    def test_single_agent_programs_keep_their_verdicts(self):
        sources = sorted((REPO / "trellis" / "examples").glob("*.trellis")) + sorted(REPO.glob("modules/**/*.trellis"))
        for source in sources:
            if trellis.load(source).explicit:
                continue
            with self.subTest(source.name):
                result = subprocess.run([sys.executable, str(TRELLIS), "check", "--engine", "system", "--expect",
                                         str(source)], capture_output=True, text=True, check=False)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
