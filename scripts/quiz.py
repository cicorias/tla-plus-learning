# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Take one of the course quizzes in the terminal.

    mise run quiz 03          the quiz of module 03
    mise run quiz final       the final exam
    mise run quiz             list the quizzes

The quizzes are plain Markdown (modules/*/quiz.md, exams/*.md); you can also
just read them - every answer is folded away under the question.
"""

from __future__ import annotations

import argparse
import random
import sys
import textwrap
from pathlib import Path

from quizformat import QuizError, parse_quiz
from tlatools import REPO_ROOT


def available() -> dict[str, Path]:
    quizzes = {path.parent.name.split("-", 1)[0]: path
               for path in sorted(REPO_ROOT.glob("modules/*/quiz.md"))}
    for path in sorted(REPO_ROOT.glob("exams/*.md")):
        quizzes[path.stem.split("-", 1)[0]] = path
    return quizzes


def ask(prompt: str, valid: list[str]) -> str:
    while True:
        try:
            reply = input(prompt).strip().upper()
        except EOFError:
            print()
            raise SystemExit(1) from None
        if reply in valid:
            return reply
        print(f"  please answer with one of: {', '.join(valid)}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("quiz", nargs="?", help="module number (e.g. 03) or `final`")
    parser.add_argument("--shuffle", action="store_true", help="ask the questions in random order")
    args = parser.parse_args()

    quizzes = available()
    if not args.quiz:
        print("Available quizzes:")
        for key, path in quizzes.items():
            print(f"  {key:<6} {path.relative_to(REPO_ROOT).as_posix()}")
        return 0

    key = args.quiz.zfill(2) if args.quiz.isdigit() else args.quiz.lower()
    if key not in quizzes:
        print(f"error: no quiz `{args.quiz}`. Try one of: {', '.join(quizzes)}", file=sys.stderr)
        return 2
    try:
        questions = parse_quiz(quizzes[key])
    except QuizError as err:
        print(f"error: {quizzes[key]}: {err}", file=sys.stderr)
        return 2
    if args.shuffle:
        random.shuffle(questions)

    score = 0
    missed = []
    for position, question in enumerate(questions, start=1):
        print()
        print(f"Question {position} of {len(questions)}")
        print(question.text)
        print()
        for letter, option in question.options.items():
            print(textwrap.indent(f"{letter}. {option}", "  "))
        print()
        reply = ask("Your answer: ", list(question.options))
        if reply == question.answer:
            score += 1
            print("Correct.")
        else:
            missed.append(question.number)
            print(f"Not quite - the answer is {question.answer}.")
        print(textwrap.indent(question.explanation, "  "))

    percent = round(100 * score / len(questions))
    print()
    print("=" * 60)
    print(f"Score: {score} / {len(questions)}  ({percent}%)")
    if missed:
        print(f"Review: {', '.join(f'Q{n}' for n in sorted(missed))}")
    print("80% or more means you are ready for the next module." if percent >= 80
          else "Below 80%: re-read the lesson sections for the questions you missed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
