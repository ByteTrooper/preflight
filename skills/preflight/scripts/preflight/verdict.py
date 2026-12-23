"""Turn a list of step results into something a human and a machine can both read."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone

from .runner import StepResult

STATUS_PASS = "pass"
STATUS_FAIL = "fail"
STATUS_EMPTY = "empty"


@dataclass(frozen=True)
class Skipped:
    """A documented command preflight chose not to run, and why."""

    command: str
    section: str
    reason: str


@dataclass
class Report:
    """The result of checking one repository."""

    target: str
    workdir: str
    steps: list[StepResult] = field(default_factory=list)
    checked_at: str = ""
    total_commands: int = 0
    skipped: list[Skipped] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.checked_at:
            self.checked_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        if not self.total_commands:
            self.total_commands = len(self.steps)

    @property
    def status(self) -> str:
        """pass, fail, or empty when the README had no runnable commands."""
        if not self.steps:
            return STATUS_EMPTY
        return STATUS_PASS if all(s.ok for s in self.steps) else STATUS_FAIL

    def failing_step(self) -> StepResult | None:
        """The first step that failed, which is where a reader would stop."""
        for step in self.steps:
            if not step.ok:
                return step
        return None

    def summary(self) -> str:
        """One paragraph a human can act on."""
        if self.status == STATUS_EMPTY:
            if self.skipped:
                return (
                    f"Nothing runnable here: {len(self.skipped)} documented command(s) "
                    "skipped because they are for another platform or pipe a remote install script."
                )
            return "No runnable commands found in the README. Nothing to check."

        elapsed = sum(s.duration_s for s in self.steps)
        skipped_note = ""
        if self.skipped:
            skipped_note = f" ({len(self.skipped)} skipped: not runnable on this machine)"
        if self.status == STATUS_PASS:
            return (
                f"README works: {len(self.steps)} command(s) ran clean in {elapsed:.1f}s{skipped_note}. "
                "A stranger could get this running from the docs."
            )

        step = self.failing_step()
        assert step is not None
        index = self.steps.index(step) + 1
        where = f' (section "{step.section}")' if step.section else ""
        reason = "timed out" if step.timed_out else f"exited {step.exit_code}"
        return (
            f"A stranger would stop at step {index} of {len(self.steps)}{where}: "
            f"`{step.command}` {reason} after {step.duration_s:.1f}s.{skipped_note}\n"
            f"  error: {step.first_error_line()}\n"
            f"  cause: {step.cause()}"
        )

    def to_dict(self) -> dict:
        """The report as plain data, for `--json` and for other tools."""
        return {
            "target": self.target,
            "workdir": self.workdir,
            "checked_at": self.checked_at,
            "status": self.status,
            "summary": self.summary(),
            "skipped": [
                {"command": k.command, "section": k.section, "reason": k.reason}
                for k in self.skipped
            ],
            "steps": [
                {
                    "command": s.command,
                    "section": s.section,
                    "exit_code": s.exit_code,
                    "duration_s": round(s.duration_s, 3),
                    "timed_out": s.timed_out,
                    "cause": s.cause(),
                    "ok": s.ok,
                }
                for s in self.steps
            ],
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2)

    def to_markdown(self) -> str:
        """A report you can commit next to the README it judges."""
        lines = [
            "# preflight report",
            "",
            f"- Target: `{self.target}`",
            f"- Checked: {self.checked_at}",
            f"- Status: **{self.status}**",
            "",
            self.summary(),
            "",
            "| # | Command | Section | Exit | Time |",
            "| --- | --- | --- | --- | --- |",
        ]
        for index, step in enumerate(self.steps, start=1):
            exit_label = "timeout" if step.timed_out else str(step.exit_code)
            lines.append(
                f"| {index} | `{step.command}` | {step.section or '-'} | {exit_label} | {step.duration_s:.1f}s |"
            )
        failing = self.failing_step()
        if failing is not None:
            lines += ["", "## What a stranger sees", "", "```"]
            lines.append(failing.first_error_line())
            lines += ["```", "", f"Likely cause: {failing.cause()}."]
        lines.append("")
        return "\n".join(lines)
