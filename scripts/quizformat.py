"""Parser for the course's quiz files (plain Markdown, standard library only).

A quiz file is ordinary Markdown that also reads well on GitHub:

    ### Q1. Question text, possibly over several lines
    - A. first option
    - B. second option
    - C. third option

    <details><summary>Answer</summary>

    **B** - why B is right.

    </details>
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


class QuizError(ValueError):
    pass


@dataclass
class Question:
    number: int
    text: str
    options: dict[str, str] = field(default_factory=dict)
    answer: str = ""
    explanation: str = ""


_HEADING = re.compile(r"^### Q(\d+)\.\s*(.*)$")
_OPTION = re.compile(r"^- ([A-F])\.\s+(.*)$")
_ANSWER = re.compile(r"^\*\*([A-F])\*\*\s*(?:[-:]\s*)?(.*)$")


def parse_quiz(path: Path) -> list[Question]:
    questions: list[Question] = []
    current: Question | None = None
    section = "none"            # text | options | answer
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.rstrip()
        heading = _HEADING.match(line)
        if heading:
            current = Question(number=int(heading.group(1)), text=heading.group(2))
            questions.append(current)
            section = "text"
            continue
        if current is None:
            continue
        if line.startswith("<details"):
            section = "answer"
            continue
        if line.startswith("</details"):
            section = "none"
            continue
        if section in ("text", "options"):
            option = _OPTION.match(line)
            if option:
                current.options[option.group(1)] = option.group(2)
                section = "options"
            elif section == "text":
                current.text += "\n" + line
            elif line.startswith("  ") and current.options:
                last = next(reversed(current.options))
                current.options[last] += "\n" + line
        elif section == "answer":
            answer = _ANSWER.match(line)
            if answer and not current.answer:
                current.answer = answer.group(1)
                current.explanation = answer.group(2)
            elif current.answer and line:
                current.explanation += "\n" + line

    if not questions:
        raise QuizError("no questions found (expected headings like `### Q1. ...`)")
    for index, question in enumerate(questions, start=1):
        where = f"Q{question.number}"
        question.text = question.text.strip()
        question.explanation = question.explanation.strip()
        if question.number != index:
            raise QuizError(f"{where}: questions must be numbered 1, 2, 3, ... (expected Q{index})")
        if len(question.options) < 2:
            raise QuizError(f"{where}: needs at least two options")
        if list(question.options) != [chr(ord("A") + i) for i in range(len(question.options))]:
            raise QuizError(f"{where}: options must be lettered A, B, C, ... in order")
        if question.answer not in question.options:
            raise QuizError(f"{where}: answer `{question.answer}` is not one of the options")
        if not question.explanation:
            raise QuizError(f"{where}: the answer needs an explanation")
    return questions
