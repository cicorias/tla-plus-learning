# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Check that the toolchain for the course is installed and working.

    mise run doctor
"""

from __future__ import annotations

import platform
import subprocess
import sys

from tlatools import REPO_ROOT, ToolError, find_jar, find_java, resolve_model, run_tlc


def main() -> int:
    problems = 0

    def report(name: str, ok: bool, detail: str) -> None:
        nonlocal problems
        problems += not ok
        print(f"{'ok  ' if ok else 'FAIL'}  {name:<12} {detail}")

    report("python", sys.version_info >= (3, 11), platform.python_version())

    try:
        java = find_java()
        version = subprocess.run([java, "-version"], capture_output=True, text=True, check=False)
        lines = [ln for ln in (version.stderr + version.stdout).splitlines() if not ln.startswith("Picked up ")]
        report("java", version.returncode == 0, lines[0] if lines else java)
    except ToolError as err:
        report("java", False, str(err))

    try:
        report("tla2tools", True, str(find_jar()))
    except ToolError as err:
        report("tla2tools", False, str(err))

    if not problems:
        try:
            model = resolve_model(REPO_ROOT / "modules" / "01-states-and-behaviors" / "TrafficLight.tla")
            outcome, _ = run_tlc(model)
            report("tlc", outcome == "pass", f"checked {model.label}: {outcome}")
        except ToolError as err:
            report("tlc", False, str(err))

    print()
    if problems:
        print("Something is missing. Run `mise install` in the repository root and try again.")
        return 1
    print("All good. Start with modules/00-orientation/README.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
