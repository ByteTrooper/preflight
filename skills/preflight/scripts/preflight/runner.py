"""Run extracted commands in a scratch copy of the repository."""

from __future__ import annotations

import os
import shutil
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

from .cause import explain

IGNORED = shutil.ignore_patterns(
    ".git", ".venv", "venv", "node_modules", "__pycache__", ".pytest_cache", "*.pyc"
)

OUTPUT_LIMIT = 8000


@dataclass
class StepResult:
    """What happened when one documented command ran."""

    command: str
    section: str
    exit_code: int
    duration_s: float
    stdout: str
    stderr: str
    timed_out: bool = False

    @property
    def ok(self) -> bool:
        return self.exit_code == 0 and not self.timed_out

    def cause(self) -> str:
        """Why this step probably failed, in plain words."""
        return explain(f"{self.stderr}\n{self.stdout}", self.exit_code)

    def first_error_line(self) -> str:
        """The most useful single line to show a human: stderr, else stdout, else the exit code."""
        for stream in (self.stderr, self.stdout):
            lines = [line.strip() for line in stream.splitlines() if line.strip()]
            if not lines:
                continue
            # A Python traceback ends with the line that actually says what went wrong.
            if any(line.startswith("Traceback (most recent call last)") for line in lines):
                return lines[-1]
            # stderr usually opens with the error; stdout usually ends with it.
            return lines[0] if stream is self.stderr else lines[-1]
        if self.timed_out:
            return "command timed out"
        return f"exited {self.exit_code} with no output"


def copy_repo(source: str | Path, destination: str | Path) -> Path:
    """Copy a repository without its VCS, virtualenvs or caches, so runs cannot dirty it."""
    target = Path(destination)
    shutil.copytree(Path(source), target, ignore=IGNORED, symlinks=True)
    return target


def build_env(extra: dict[str, str] | None = None) -> dict[str, str]:
    """A child environment that tells tools not to be interactive."""
    env = dict(os.environ)
    env.update({"CI": "1", "PREFLIGHT": "1", "PYTHONUNBUFFERED": "1", "NO_COLOR": "1"})
    if extra:
        env.update(extra)
    return env


def run_command(
    command: str,
    cwd: str | Path,
    section: str = "",
    timeout: float = 300.0,
    env: dict[str, str] | None = None,
) -> StepResult:
    """Run one command through `bash -lc` and capture what a reader would have seen."""
    started = time.monotonic()
    try:
        completed = subprocess.run(
            ["bash", "-lc", command],
            cwd=str(cwd),
            capture_output=True,
            text=True,
            timeout=timeout,
            env=env or build_env(),
            start_new_session=True,
        )
        duration = time.monotonic() - started
        return StepResult(
            command=command,
            section=section,
            exit_code=completed.returncode,
            duration_s=duration,
            stdout=completed.stdout[-OUTPUT_LIMIT:],
            stderr=completed.stderr[-OUTPUT_LIMIT:],
        )
    except subprocess.TimeoutExpired as expired:
        duration = time.monotonic() - started
        return StepResult(
            command=command,
            section=section,
            exit_code=124,
            duration_s=duration,
            stdout=_as_text(expired.stdout)[-OUTPUT_LIMIT:],
            stderr=_as_text(expired.stderr)[-OUTPUT_LIMIT:],
            timed_out=True,
        )


def _as_text(value: bytes | str | None) -> str:
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return value


def run_steps(
    commands,
    cwd: str | Path,
    timeout: float = 300.0,
    keep_going: bool = False,
    env: dict[str, str] | None = None,
) -> list[StepResult]:
    """Run commands in order, stopping at the first failure unless `keep_going`."""
    child_env = env or build_env()
    results: list[StepResult] = []
    for command in commands:
        result = run_command(
            command.text,
            cwd=cwd,
            section=command.section,
            timeout=timeout,
            env=child_env,
        )
        results.append(result)
        if not result.ok and not keep_going:
            break
    return results
