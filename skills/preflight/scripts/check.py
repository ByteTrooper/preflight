#!/usr/bin/env python3
"""Run the preflight checker that ships with this skill.

Usage, from the repository you want to check:

    python3 <skill>/scripts/check.py .

Arguments are passed straight to `preflight check`, so every flag in SKILL.md
works. The checker is bundled next to this file, so the skill needs nothing
installed and nothing fetched.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
# The bundled copy goes first on the path, so this works wherever the skill sits,
# including inside another checkout that has its own `preflight` package.
sys.path.insert(0, str(HERE))

from preflight.cli import main  # noqa: E402  (imported after the path is set)


if __name__ == "__main__":
    argv = sys.argv[1:]
    if not argv or argv[0] not in ("check", "--version", "-h", "--help"):
        argv = ["check", *argv]
    raise SystemExit(main(argv))
