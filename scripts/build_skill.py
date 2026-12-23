"""Copy the preflight package into the Claude skill folder.

The skill has to work when its folder is dropped into ~/.claude/skills, so it
carries its own copy of the checker. This script is the only way that copy is
made: `--check` reports drift without writing, and CI runs it, so the skill
cannot ship a stale checker.
"""

from __future__ import annotations

import filecmp
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "preflight"
TARGET = ROOT / "skills" / "preflight" / "scripts" / "preflight"


def drift() -> list[str]:
    """Return the ways the skill's copy differs from the package; empty when they match."""
    if not TARGET.is_dir():
        return [f"{TARGET.relative_to(ROOT)} is missing"]

    problems: list[str] = []
    source_files = {p.name for p in SOURCE.glob("*.py")}
    target_files = {p.name for p in TARGET.glob("*.py")}
    for name in sorted(source_files - target_files):
        problems.append(f"{name} is in the package but not in the skill")
    for name in sorted(target_files - source_files):
        problems.append(f"{name} is in the skill but not in the package")
    for name in sorted(source_files & target_files):
        if not filecmp.cmp(SOURCE / name, TARGET / name, shallow=False):
            problems.append(f"{name} differs from the package")
    return problems


def sync() -> list[str]:
    """Copy the package over the skill's copy, drop stale files, and return what changed."""
    TARGET.mkdir(parents=True, exist_ok=True)
    source_files = {p.name: p for p in SOURCE.glob("*.py")}
    changed: list[str] = []
    for name, path in sorted(source_files.items()):
        destination = TARGET / name
        if destination.is_file() and filecmp.cmp(path, destination, shallow=False):
            continue
        shutil.copyfile(path, destination)
        changed.append(name)
    for stale in sorted(TARGET.glob("*.py")):
        if stale.name not in source_files:
            stale.unlink()
            changed.append(f"-{stale.name}")
    return changed


def main(argv: list[str] | None = None) -> int:
    """Sync the bundle, or with --check report drift: 0 when clean, 1 when drifted."""
    args = sys.argv[1:] if argv is None else argv
    if "--check" in args:
        problems = drift()
        for problem in problems:
            print(problem)
        return 0 if not problems else 1
    changed = sync()
    print("skill bundle up to date" if not changed else "updated: " + ", ".join(changed))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
