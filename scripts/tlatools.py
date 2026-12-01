"""Shared helpers for the course scripts (standard library only).

Everything here must work unchanged on macOS, Linux and Windows.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
JAR_NAME = "tla2tools.jar"


class ToolError(RuntimeError):
    """A problem with the local toolchain that the learner has to fix."""


def find_jar() -> Path:
    """Locate tla2tools.jar: $TLA2TOOLS_JAR, then PATH, then `mise where`."""
    override = os.environ.get("TLA2TOOLS_JAR")
    if override:
        path = Path(override)
        if path.is_file():
            return path
        raise ToolError(f"TLA2TOOLS_JAR points at {override}, which is not a file")

    # mise puts the install directory of the http:tla2tools tool on PATH.
    for entry in os.environ.get("PATH", "").split(os.pathsep):
        if entry and (Path(entry) / JAR_NAME).is_file():
            return Path(entry) / JAR_NAME

    mise = shutil.which("mise")
    if mise:
        result = subprocess.run(
            [mise, "where", "http:tla2tools"],
            capture_output=True, text=True, cwd=REPO_ROOT, check=False,
        )
        candidate = Path(result.stdout.strip()) / JAR_NAME
        if result.returncode == 0 and candidate.is_file():
            return candidate

    raise ToolError(
        f"Cannot find {JAR_NAME}. Run `mise install` in the repository root, "
        "then run this through mise (`mise run ...`) so the tools are on PATH."
    )


def find_java() -> str:
    java = shutil.which("java")
    if not java:
        raise ToolError("Cannot find `java`. Run `mise install` in the repository root.")
    return java


def _run_java(args: list[str], cwd: Path, tmpdir: str | None = None) -> tuple[int, str]:
    jvm = ["-XX:+UseParallelGC"]
    if tmpdir:
        # TLC unpacks its standard modules into the JVM temp directory; a
        # private one per run keeps parallel runs from tripping over each other.
        jvm.append(f"-Djava.io.tmpdir={tmpdir}")
    result = subprocess.run(
        [find_java(), *jvm, "-cp", str(find_jar()), *args],
        cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding="utf-8", errors="replace", check=False,
    )
    # Drop JVM chatter such as "Picked up JAVA_TOOL_OPTIONS: ...".
    lines = [ln for ln in result.stdout.splitlines() if not ln.startswith("Picked up ")]
    return result.returncode, "\n".join(lines) + "\n"


# --------------------------------------------------------------------------
# Config files and the expectations written in their first lines
# --------------------------------------------------------------------------

@dataclass(frozen=True)
class Model:
    """One TLC run: a module plus one of its .cfg files."""

    spec: Path
    cfg: Path

    @property
    def label(self) -> str:
        try:
            return self.cfg.relative_to(REPO_ROOT).as_posix()
        except ValueError:
            return str(self.cfg)


def spec_for_cfg(cfg: Path) -> Path:
    """Foo.cfg and Foo.anything.cfg both belong to Foo.tla."""
    return cfg.with_name(cfg.name.split(".", 1)[0] + ".tla")


def resolve_model(target: Path, config: str | None = None) -> Model:
    """Accept Foo.tla, Foo.cfg or Foo.variant.cfg and work out the pair."""
    target = target.resolve()
    if target.suffix == ".cfg":
        cfg, spec = target, spec_for_cfg(target)
    else:
        spec = target if target.suffix == ".tla" else target.with_suffix(".tla")
        if config:
            cfg = Path(config)
            if not cfg.is_absolute():
                in_cwd = Path.cwd() / cfg
                cfg = in_cwd if in_cwd.is_file() else spec.parent / cfg
        else:
            cfg = spec.with_suffix(".cfg")
    if not spec.is_file():
        raise ToolError(f"No such module: {spec}")
    if not cfg.is_file():
        raise ToolError(f"No such config file: {cfg}")
    return Model(spec=spec, cfg=cfg.resolve())


_EXPECT = re.compile(r"^\\\*\s*EXPECT:\s*(.+?)\s*$", re.MULTILINE)


def expected_outcome(cfg: Path) -> str | None:
    """Read the `\\* EXPECT: ...` line of a config file, if it has one."""
    match = _EXPECT.search(cfg.read_text(encoding="utf-8"))
    return " ".join(match.group(1).split()) if match else None


# --------------------------------------------------------------------------
# Running the tools
# --------------------------------------------------------------------------

_OUTCOMES = [
    (re.compile(r"Error: Invariant (\S+) is violated"), "invariant {0}"),
    (re.compile(r"Error: Action property .* is violated"), "property"),
    (re.compile(r"Error: Deadlock reached"), "deadlock"),
    (re.compile(r"Error: Temporal properties were violated"), "liveness"),
    (re.compile(r"Error: Assumption .* is false"), "assumption"),
    (re.compile(r"Model checking completed\. No error has been found"), "pass"),
]


def classify(output: str) -> str:
    """Boil TLC's output down to one of the EXPECT vocabulary strings."""
    for pattern, template in _OUTCOMES:
        match = pattern.search(output)
        if match:
            return template.format(*match.groups())
    # Simulation mode (-simulate) has no "completed" message: no news is good news.
    if "Running Random Simulation" in output and "Error:" not in output and "Finished in" in output:
        return "pass"
    return "error"


def run_tlc(model: Model, extra_args: list[str] | None = None) -> tuple[str, str]:
    """Run TLC on a model. Returns (outcome, full output)."""
    with tempfile.TemporaryDirectory(prefix="tlc-") as metadir:
        args = [
            "tlc2.TLC",
            "-metadir", metadir,
            "-config", str(model.cfg),
            "-workers", "auto",
            *(extra_args or []),
            model.spec.name,
        ]
        _, output = _run_java(args, cwd=model.spec.parent, tmpdir=metadir)
    return classify(output), output


def run_pcal(spec: Path) -> tuple[int, str]:
    """Translate the PlusCal algorithm inside a module, in place."""
    spec = spec.resolve()
    code, output = _run_java(["pcal.trans", "-nocfg", spec.name], cwd=spec.parent)
    backup = spec.with_suffix(".old")
    if backup.exists():
        backup.unlink()
    return code, output


def discover_models(root: Path = REPO_ROOT) -> list[Model]:
    """Every hand-written model in the course (a .cfg next to its module)."""
    models = []
    for top in ("modules", "trellis", "capstone", "exams"):
        for cfg in sorted((root / top).rglob("*.cfg")):
            spec = spec_for_cfg(cfg)
            if spec.is_file() and "generated" not in cfg.parts:      # Trellis output
                models.append(Model(spec=spec, cfg=cfg))
    return models
