"""Find the shell commands a first-time reader would run from a README."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

FENCE_RE = re.compile(r"^\s*```(?P<lang>[A-Za-z0-9_+.-]*)\s*$")
HEADING_RE = re.compile(r"^\s{0,3}(?P<hashes>#{1,6})\s+(?P<title>.+?)\s*#*\s*$")

SHELL_LANGS = frozenset(
    {"bash", "sh", "shell", "zsh", "console", "shell-session", "sh-session"}
)
PROMPT = "$ "


@dataclass(frozen=True)
class Command:
    """One command line extracted from a README block."""

    text: str
    section: str
    line_no: int
    block: int


@dataclass
class ParsedReadme:
    """Everything preflight learned from one README file."""

    path: Path
    commands: list[Command] = field(default_factory=list)
    sections: list[str] = field(default_factory=list)

    def in_sections(self, wanted: list[str]) -> list[Command]:
        """Commands whose section contains any of the wanted substrings, case-insensitive."""
        if not wanted:
            return list(self.commands)
        needles = [w.lower() for w in wanted]
        return [c for c in self.commands if any(n in c.section.lower() for n in needles)]


def _commands_in_block(lines: list[tuple[int, str]]) -> list[tuple[int, str]]:
    """Return (line number, command) pairs for one fenced block.

    Handles `$` prompts, `#` comments, and backslash continuations. When a block
    uses `$` prompts, lines without one are treated as program output.
    """
    has_prompt = any(raw.strip().startswith(PROMPT) for _, raw in lines)
    found: list[tuple[int, str]] = []
    pending: str | None = None
    start = 0

    for line_no, raw in lines:
        text = raw.strip()
        if pending is not None:
            pending = f"{pending}\n{text}"
            if text.endswith("\\"):
                continue
            found.append((start, pending))
            pending = None
            continue
        if not text or text.startswith("#"):
            continue
        if has_prompt and not text.startswith(PROMPT):
            continue
        if text.startswith(PROMPT):
            text = text[len(PROMPT) :].strip()
        if not text:
            continue
        pending, start = text, line_no
        if text.endswith("\\"):
            continue
        found.append((start, pending))
        pending = None

    if pending is not None:
        found.append((start, pending))
    return found


def parse_readme(path: str | Path) -> ParsedReadme:
    """Parse a README file into commands, each tagged with its section heading."""
    readme_path = Path(path)
    text = readme_path.read_text(encoding="utf-8", errors="replace")
    parsed = ParsedReadme(path=readme_path)

    section = ""
    in_fence = False
    lang = ""
    block_lines: list[tuple[int, str]] = []
    block_index = -1

    def close_block() -> None:
        if not block_lines:
            return
        for line_no, command in _commands_in_block(block_lines):
            parsed.commands.append(
                Command(text=command, section=section, line_no=line_no, block=block_index)
            )

    for line_no, line in enumerate(text.splitlines(), start=1):
        if in_fence:
            if line.strip() == "```":
                close_block()
                in_fence, lang, block_lines = False, "", []
            else:
                block_lines.append((line_no, line))
            continue

        fence = FENCE_RE.match(line)
        if fence:
            if fence.group("lang").lower() not in SHELL_LANGS:
                continue
            in_fence, lang, block_lines = True, fence.group("lang").lower(), []
            block_index += 1
            continue

        heading = HEADING_RE.match(line)
        if heading:
            section = heading.group("title").strip()
            if section and section not in parsed.sections:
                parsed.sections.append(section)

    if in_fence:
        close_block()

    return parsed
