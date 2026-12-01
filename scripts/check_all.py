# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Verify the whole course: every model, every quiz, every Trellis example.

    mise run check                 everything
    mise run check 05 trellis      only paths containing "05" or "trellis"

Each .cfg file starts with a line such as `\\* EXPECT: invariant NoOverdraft`.
Many models in this course are *supposed* to fail - finding the bug is the
lesson - so a check passes when TLC's outcome equals the expectation.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from quizformat import QuizError, parse_quiz
from tlatools import REPO_ROOT, Model, ToolError, discover_models, expected_outcome, find_jar, run_tlc


def check_model(model: Model) -> tuple[str, bool, str]:
    expected = expected_outcome(model.cfg)
    if expected is None:
        return model.label, False, "missing `\\* EXPECT:` line"
    outcome, output = run_tlc(model)
    if outcome == expected:
        return model.label, True, outcome
    tail = "\n".join(output.strip().splitlines()[-15:])
    return model.label, False, f"expected `{expected}` but got `{outcome}`\n{tail}"


def check_quiz(path: Path) -> tuple[str, bool, str]:
    label = path.relative_to(REPO_ROOT).as_posix()
    try:
        questions = parse_quiz(path)
    except QuizError as err:
        return label, False, str(err)
    return label, True, f"{len(questions)} questions"


def check_trellis(path: Path) -> tuple[str, bool, str]:
    label = path.relative_to(REPO_ROOT).as_posix()
    result = subprocess.run(
        [sys.executable, str(REPO_ROOT / "trellis" / "trellis.py"), "check", str(path), "--expect"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=False,
    )
    if result.returncode != 0:
        return label, False, (result.stdout + result.stderr).strip()
    summary = result.stdout.strip().splitlines()[-1]
    if (path.parent / "generated").is_dir():
        fresh = subprocess.run(
            [sys.executable, str(REPO_ROOT / "trellis" / "trellis.py"), "compile", str(path), "--verify"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", check=False,
        )
        if fresh.returncode != 0:
            return label, False, fresh.stdout.strip() + "\nrun: mise run trellis compile " + label
    return label, True, summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("filters", nargs="*", help="only run checks whose path contains one of these")
    args = parser.parse_args()

    try:
        find_jar()
    except ToolError as err:
        print(f"error: {err}", file=sys.stderr)
        return 2

    jobs = []
    for model in discover_models():
        jobs.append((model.label, check_model, model))
    for quiz in sorted(REPO_ROOT.glob("modules/*/quiz.md")) + sorted(REPO_ROOT.glob("exams/*.md")):
        jobs.append((quiz.relative_to(REPO_ROOT).as_posix(), check_quiz, quiz))
    for source in sorted(REPO_ROOT.glob("trellis/examples/*.trellis")) + sorted(REPO_ROOT.glob("capstone/**/*.trellis")):
        jobs.append((source.relative_to(REPO_ROOT).as_posix(), check_trellis, source))

    if args.filters:
        jobs = [job for job in jobs if any(f in job[0] for f in args.filters)]
    if not jobs:
        print("nothing to check")
        return 1

    workers = max(1, min(4, (os.cpu_count() or 2) // 2))
    failures = 0
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for label, ok, detail in pool.map(lambda job: job[1](job[2]), jobs):
            first, *rest = detail.splitlines() or [""]
            print(f"{'ok  ' if ok else 'FAIL'}  {label}  [{first}]")
            for line in rest:
                print(f"        {line}")
            failures += not ok

    print("-" * 72)
    print(f"{len(jobs) - failures} of {len(jobs)} checks passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
