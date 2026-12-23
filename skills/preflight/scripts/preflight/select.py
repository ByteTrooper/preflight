"""Choose the quickstart path through a README, not every command in it."""

from __future__ import annotations

from dataclasses import dataclass

from .readme_parse import Command

QUICKSTART_WORDS = (
    "install",
    "installation",
    "setup",
    "set up",
    "quickstart",
    "quick start",
    "getting started",
    "get started",
    "first steps",
    "try it",
    "run it",
    "run the",
    "start it",
)

DEFAULT_LIMIT = 10


@dataclass
class Selection:
    """The commands to run, and what was left out."""

    commands: list[Command]
    omitted: int = 0
    reason: str = ""


def _is_quickstart(command: Command) -> bool:
    section = command.section.lower()
    return any(word in section for word in QUICKSTART_WORDS)


def select(commands: list[Command], run_all: bool = False, limit: int = DEFAULT_LIMIT) -> Selection:
    """Pick the commands a first-time reader would actually try.

    Quickstart sections first (install, setup, getting started); if the README
    has none, the first block that holds a command. `run_all` keeps everything.
    """
    if not commands:
        return Selection(commands=[], reason="no commands")

    if run_all:
        chosen, reason = list(commands), "every command in the README"
    else:
        quickstart = [c for c in commands if _is_quickstart(c)]
        if quickstart:
            chosen, reason = quickstart, "the quickstart sections"
        else:
            first_block = commands[0].block
            chosen = [c for c in commands if c.block == first_block]
            reason = "the first block, since no section reads like a quickstart"

    omitted = len(chosen) - limit if len(chosen) > limit else 0
    return Selection(commands=chosen[:limit], omitted=max(omitted, 0), reason=reason)
