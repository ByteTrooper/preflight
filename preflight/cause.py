"""Turn a failed command's output into a cause a human can act on."""

from __future__ import annotations

import re

RULES: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"command not found|: not found\b", re.I),
     "a program the README assumes is installed is not installed here"),
    (re.compile(r"No module named|ModuleNotFoundError|ImportError", re.I),
     "a Python module is missing; the README's install step does not cover it"),
    (re.compile(r"Address already in use|EADDRINUSE", re.I),
     "something is already listening on that port"),
    (re.compile(r"No such file or directory|ENOENT|can't open file", re.I),
     "the README names a file or directory that is not in the repo"),
    (re.compile(r"Permission denied|EACCES", re.I),
     "needs a permission this machine does not have"),
    (re.compile(r"401|403|Unauthorized|Forbidden|API key|api_key|token", re.I),
     "needs credentials the README does not say how to provide"),
    (re.compile(r"EACCES|npm ERR! code E", re.I),
     "a package manager refused the command"),
]


def explain(output: str, exit_code: int) -> str:
    """A short cause, or a neutral fallback when the output matches nothing known."""
    if exit_code == 127:
        return RULES[0][1]
    for pattern, cause in RULES:
        if pattern.search(output):
            return cause
    return "the command failed; the output above is the whole story"
