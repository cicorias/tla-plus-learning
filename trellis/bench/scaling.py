"""How checking cost grows with the number of sub-agents.

    python3 trellis/bench/scaling.py [--max N] [--mode sync|async|both]

For N = 1..max it builds an orchestrator with N sub-agents (each with an
untrusted tool, an external tool and a step limit), checks the whole-system
`never` and `terminates` assertions, and prints distinct states and wall time
per assertion. Nothing here is part of the language; it is evidence for the
paper's evaluation section.
"""

from __future__ import annotations

import argparse
import re
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import trellis  # noqa: E402
from tlatools import Model, run_tlc  # noqa: E402

_DISTINCT = re.compile(r"([\d,]+) distinct states found")


def program(workers: int, mode: str) -> str:
    lines = [f"system Scale{mode.capitalize()}{workers}",
             "assert never @external when tainted and private",
             "assert terminates",
             "agent Lead",
             "tool read_notes private",
             "limit steps 3"]
    lines += [f"delegate Worker{i} {mode}" for i in range(1, workers + 1)]
    if mode == "async":
        lines += [f"rule join Worker{i}" for i in range(1, workers + 1)]
    for i in range(1, workers + 1):
        lines += [f"agent Worker{i}", "tool browse untrusted", "tool post external", "limit steps 2",
                  "rule deny @external when tainted and private"]
    return "\n".join(lines) + "\n"


def measure(source: str) -> list[tuple[str, int, float]]:
    system = trellis.parse_system(source)
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for index, item in enumerate(system.assertions, start=1):
            tla, cfg = trellis.generate(system, "bench.trellis", only=index)
            spec, config = Path(tmp) / f"{system.name}.tla", Path(tmp) / f"{system.name}.cfg"
            spec.write_text(tla)
            config.write_text(cfg)
            started = time.monotonic()
            outcome, output = run_tlc(Model(spec=spec, cfg=config))
            elapsed = time.monotonic() - started
            if outcome != "pass":
                raise SystemExit(f"unexpected outcome {outcome} for {item.text}\n{output}")
            found = _DISTINCT.findall(output)
            rows.append((item.kind, int(found[-1].replace(",", "")) if found else 0, elapsed))
    return rows


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--max", type=int, default=3)
    parser.add_argument("--mode", choices=("sync", "async", "both"), default="both")
    args = parser.parse_args()
    modes = ("sync", "async") if args.mode == "both" else (args.mode,)
    print(f"{'mode':<6} {'agents':>6} {'assertion':<11} {'distinct states':>16} {'seconds':>8}")
    for mode in modes:
        for workers in range(1, args.max + 1):
            for kind, states, seconds in measure(program(workers, mode)):
                print(f"{mode:<6} {workers + 1:>6} {kind:<11} {states:>16,} {seconds:>8.1f}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
