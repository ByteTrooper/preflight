"""Decide which documented commands this machine should actually run.

A README is written for everyone. Some of its commands are for Windows, some
need root, some pipe a remote script into a shell. Running all of them and
calling the failures "your README is broken" would be dishonest, so preflight
skips them and says why.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

REMOTE_INSTALL = re.compile(r"\|\s*(sudo\s+)?(ba|z|k|fi)?sh\b")

PLATFORM_HEADS = frozenset(
    {
        "powershell", "pwsh", "irm", "iex", "choco", "winget",
        "brew", "apt", "apt-get", "dnf", "yum", "pacman", "pkg",
        "sudo", "systemctl", "service", "launchctl",
    }
)


@dataclass(frozen=True)
class Decision:
    """Whether to run one documented command, and why not when we do not."""

    run: bool
    reason: str = ""


def head_of(command: str) -> str:
    """The program a command starts with, ignoring a leading `$` prompt."""
    text = command.strip()
    if text.startswith("$ "):
        text = text[2:].strip()
    parts = text.split()
    return parts[0] if parts else ""


def decide(command: str, allow_remote_installs: bool = False) -> Decision:
    """Run it, or skip it with a reason a human can accept."""
    head = head_of(command)
    if head in PLATFORM_HEADS:
        return Decision(False, f"`{head}` is for another platform or needs root here")
    if REMOTE_INSTALL.search(command) and not allow_remote_installs:
        return Decision(False, "pipes a downloaded install script into a shell")
    return Decision(True)
