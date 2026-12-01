# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Translate the PlusCal algorithm in a module into TLA+ (in place).

    mise run pcal modules/05-concurrency-and-pluscal/Counter.tla

The translator rewrites the text between `\\* BEGIN TRANSLATION` and
`\\* END TRANSLATION` (or adds that block after the algorithm).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from tlatools import ToolError, run_pcal


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("spec", type=Path, help="the .tla file containing the algorithm")
    args = parser.parse_args()
    if not args.spec.is_file():
        print(f"error: no such file: {args.spec}", file=sys.stderr)
        return 2
    try:
        code, output = run_pcal(args.spec)
    except ToolError as err:
        print(f"error: {err}", file=sys.stderr)
        return 2
    sys.stdout.write(output)
    return code


if __name__ == "__main__":
    sys.exit(main())
