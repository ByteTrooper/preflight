"""Command line entry point for preflight."""

from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

from . import __version__
from .policy import decide
from .readme_parse import parse_readme
from .select import DEFAULT_LIMIT, select
from .runner import copy_repo, run_steps
from .verdict import Report, Skipped

BOLD = "\033[1m"
RED = "\033[31m"
GREEN = "\033[32m"
DIM = "\033[2m"
RESET = "\033[0m"


def _paint(text: str, colour: str, enabled: bool) -> str:
    return f"{colour}{text}{RESET}" if enabled else text


def build_parser() -> argparse.ArgumentParser:
    """The CLI surface. Kept in one place so tests can drive it."""
    parser = argparse.ArgumentParser(
        prog="preflight",
        description="Check whether a repository's README actually works.",
    )
    parser.add_argument("--version", action="version", version=f"preflight {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    check = sub.add_parser("check", help="run the commands a README documents")
    check.add_argument("path", nargs="?", default=".", help="repository to check (default: .)")
    check.add_argument("--section", action="append", default=[], help="only sections matching this text")
    check.add_argument("--timeout", type=float, default=300.0, help="seconds per command (default: 300)")
    check.add_argument("--keep-going", action="store_true", help="continue after a failure")
    check.add_argument("--in-place", action="store_true", help="run in the repo instead of a copy")
    check.add_argument("--list", action="store_true", help="print the commands without running them")
    check.add_argument("--all", action="store_true", help="run every command in the README, not just the quickstart")
    check.add_argument("--limit", type=int, default=DEFAULT_LIMIT, help=f"most commands to run (default: {DEFAULT_LIMIT})")
    check.add_argument("--json", action="store_true", help="machine-readable output")
    check.add_argument("--markdown", metavar="PATH", help="write a markdown report here")
    check.add_argument(
        "--allow-remote-installs",
        action="store_true",
        help="also run commands that pipe a downloaded script into a shell",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the CLI and return a process exit code: 0 pass, 1 fail, 2 usage."""
    args = build_parser().parse_args(argv)
    if args.command != "check":
        return 2

    target = Path(args.path).resolve()
    readme = target / "README.md"
    if not readme.is_file():
        print(f"no README.md in {target}", file=sys.stderr)
        return 2

    parsed = parse_readme(readme)
    if args.section:
        commands = parsed.in_sections(args.section)
        selection_reason = "the sections you asked for"
        omitted = 0
    else:
        selection = select(parsed.commands, run_all=args.all, limit=args.limit)
        commands, selection_reason, omitted = selection.commands, selection.reason, selection.omitted

    if not commands:
        print("No runnable commands found in the README. Nothing to check.")
        return 0

    if args.list:
        print(f"# {len(commands)} command(s) from {selection_reason}")
        for index, command in enumerate(commands, start=1):
            verdict = decide(command.text, args.allow_remote_installs)
            label = "run " if verdict.run else "skip"
            print(f"{index:>3}  {label}  [{command.section or '-'}]  {command.text}")
        return 0

    runnable, skipped = [], []
    for command in commands:
        verdict = decide(command.text, args.allow_remote_installs)
        if verdict.run:
            runnable.append(command)
        else:
            skipped.append(Skipped(command=command.text, section=command.section, reason=verdict.reason))

    colour = sys.stdout.isatty()
    with tempfile.TemporaryDirectory(prefix="preflight-check-") as scratch:
        if args.in_place:
            workdir = target
        else:
            workdir = copy_repo(target, Path(scratch) / target.name)

        print(
            f"{_paint('preflight ' + __version__, BOLD, colour)} - {workdir}\n"
            f"README: {len(commands)} command(s) from {selection_reason}"
            f" ({len(parsed.sections)} sections in the file)\n"
        )
        steps = run_steps(
            runnable,
            cwd=workdir,
            timeout=args.timeout,
            keep_going=args.keep_going,
        )

    report = Report(
        target=str(target),
        workdir=str(workdir),
        steps=steps,
        total_commands=len(commands),
        skipped=skipped,
    )

    for index, step in enumerate(steps, start=1):
        label = _paint("PASS", GREEN, colour) if step.ok else _paint("FAIL", RED, colour)
        print(f"  {label}  {index:>2}  {step.command[:58]:<58} {step.duration_s:>6.1f}s")

    for item in skipped:
        print(f"  {_paint('SKIP', DIM, colour)}  --  {item.command[:58]:<58} {item.reason}")

    if report.status != "pass":
        print()
        print(report.summary())

    if omitted:
        print(f"\n{_paint('note', DIM, colour)}: {omitted} more command(s) in this README were not run. Use --all.")

    if args.markdown:
        Path(args.markdown).write_text(report.to_markdown(), encoding="utf-8")
        print(f"\n{_paint('report written', DIM, colour)}: {args.markdown}")

    if args.json:
        print(report.to_json())

    return 0 if report.status in ("pass", "empty") else 1


if __name__ == "__main__":
    raise SystemExit(main())
