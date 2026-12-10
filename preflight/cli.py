"""Command line entry point for preflight."""

from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

from . import __version__
from .readme_parse import parse_readme
from .runner import copy_repo, run_steps
from .verdict import Report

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
    check.add_argument("--json", action="store_true", help="machine-readable output")
    check.add_argument("--markdown", metavar="PATH", help="write a markdown report here")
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
    commands = parsed.in_sections(args.section)

    if not commands:
        print("No runnable commands found in the README. Nothing to check.")
        return 0

    if args.list:
        for index, command in enumerate(commands, start=1):
            print(f"{index:>3}  [{command.section or '-'}]  {command.text}")
        return 0

    colour = sys.stdout.isatty()
    with tempfile.TemporaryDirectory(prefix="preflight-check-") as scratch:
        if args.in_place:
            workdir = target
        else:
            workdir = copy_repo(target, Path(scratch) / target.name)

        print(
            f"{_paint('preflight ' + __version__, BOLD, colour)} - {workdir}\n"
            f"README: {len(commands)} command(s) in {len(parsed.sections)} section(s)\n"
        )
        steps = run_steps(
            commands,
            cwd=workdir,
            timeout=args.timeout,
            keep_going=args.keep_going,
        )

    report = Report(target=str(target), workdir=str(workdir), steps=steps, total_commands=len(commands))

    for index, step in enumerate(steps, start=1):
        label = _paint("PASS", GREEN, colour) if step.ok else _paint("FAIL", RED, colour)
        print(f"  {label}  {index:>2}  {step.command[:58]:<58} {step.duration_s:>6.1f}s")

    if report.status == "fail":
        print()
        print(report.summary())

    if args.markdown:
        Path(args.markdown).write_text(report.to_markdown(), encoding="utf-8")
        print(f"\n{_paint('report written', DIM, colour)}: {args.markdown}")

    if args.json:
        print(report.to_json())

    return 0 if report.status == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
