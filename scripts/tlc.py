# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Run the TLC model checker on one model.

    mise run tlc modules/01-states-and-behaviors/TrafficLight.tla
    mise run tlc modules/03-actions-and-invariants/DieHard.solve.cfg
    mise run tlc Foo.tla -- -simulate num=100     (arguments after -- go to TLC)

A model is a module (Foo.tla) plus a config file. By default Foo.tla is
checked with Foo.cfg; pass a .cfg file (Foo.variant.cfg) to pick another one.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from tlatools import ToolError, expected_outcome, resolve_model, run_tlc


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("target", type=Path, help="a .tla module or a .cfg file")
    parser.add_argument("--config", help="config file to use instead of <Module>.cfg")
    # Anything this script does not recognise is handed to TLC unchanged.
    args, tlc_args = parser.parse_known_args()
    tlc_args = [arg for arg in tlc_args if arg != "--"]

    try:
        model = resolve_model(args.target, args.config)
        outcome, output = run_tlc(model, tlc_args)
    except ToolError as err:
        print(f"error: {err}", file=sys.stderr)
        return 2

    sys.stdout.write(output)
    print("-" * 72)
    print(f"model   : {model.label}")
    print(f"outcome : {outcome}")
    expected = expected_outcome(model.cfg)
    if expected:
        verdict = "as the course expects" if expected == outcome else "NOT what the course expects"
        print(f"expected: {expected}  ({verdict})")
        return 0 if expected == outcome else 1
    return 0 if outcome == "pass" else 1


if __name__ == "__main__":
    sys.exit(main())
