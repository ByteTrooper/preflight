"""Check every repository on the watchlist and keep one issue per failure.

Run by .github/workflows/watchlist.yml. Clones each watched repository into a
scratch directory, runs preflight against it, then opens or closes an issue
depending on the result.

Credentials: the default GITHUB_TOKEN only works on this repository. To watch
another repository, add a secret named WATCHLIST_TOKEN with issues: write on
those repositories; this script prefers it when it is set.

The token is never passed to the checked repository's commands. The check runs
with a scrubbed environment, and every report is redacted before it is published.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WATCHLIST = ROOT / "watchlist.yml"
LABEL = "watchlist"
TITLE = "[watchlist] {repo}: README check failing"
API = "https://api.github.com"
CLONE_TIMEOUT = 300
CHECK_TIMEOUT = 1800

# Anything whose name looks like a credential is kept out of the environment the
# watched repository's own commands run in.
SECRET_NAME = re.compile(r"token|secret|key|password|credential|auth", re.IGNORECASE)
# Shapes worth redacting even when the value came from somewhere else.
SECRET_VALUE = re.compile(r"(gh[pousr]_[A-Za-z0-9]{16,}|github_pat_[A-Za-z0-9_]{20,})")


def token() -> str:
    """Return the credential used for issue writes, preferring WATCHLIST_TOKEN."""
    return (os.environ.get("WATCHLIST_TOKEN") or os.environ.get("GITHUB_TOKEN") or "").strip()


def scrub(text: str) -> str:
    """Remove the token and anything that looks like one from a report."""
    for value in filter(None, (os.environ.get("WATCHLIST_TOKEN"), os.environ.get("GITHUB_TOKEN"))):
        text = text.replace(value, "[redacted]")
    return SECRET_VALUE.sub("[redacted]", text)


def clean_env() -> dict[str, str]:
    """Return the environment to give a checked repository's commands."""
    return {k: v for k, v in os.environ.items() if not SECRET_NAME.search(k)}


def repos() -> list[str]:
    """Return the repository slugs listed under `repos:` in watchlist.yml."""
    out: list[str] = []
    in_list = False
    for raw in WATCHLIST.read_text().splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        if line.strip() == "repos:":
            in_list = True
            continue
        if in_list and line.lstrip().startswith("- "):
            out.append(line.lstrip()[2:].strip().strip('"').strip("'"))
        elif in_list:
            in_list = False
    return out


def check(repo: str) -> tuple[bool, str]:
    """Clone the repo and run preflight on it. Return (passed, report)."""
    slug = repo.replace("/", "-")
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / slug
        try:
            clone = subprocess.run(
                ["git", "clone", "--depth", "1", f"https://github.com/{repo}.git", str(target)],
                capture_output=True, text=True, timeout=CLONE_TIMEOUT, env=clean_env(),
            )
        except subprocess.TimeoutExpired:
            return False, f"Cloning {repo} took longer than {CLONE_TIMEOUT} seconds and was stopped."
        if clone.returncode != 0:
            return False, f"Could not clone {repo}:\n\n```\n{clone.stderr.strip()[:1500]}\n```"
        try:
            run = subprocess.run(
                [sys.executable, "-m", "preflight", "check", str(target)],
                capture_output=True, text=True, timeout=CHECK_TIMEOUT, cwd=ROOT, env=clean_env(),
            )
        except subprocess.TimeoutExpired:
            return False, f"Checking {repo} took longer than {CHECK_TIMEOUT} seconds and was stopped."
        return run.returncode == 0, (run.stdout + run.stderr).strip()[-6000:]


def api(method: str, path: str, credential: str, payload: dict | None = None):
    """Call the GitHub REST API and return the decoded JSON body."""
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        API + path, data=data, method=method,
        headers={
            "Authorization": f"Bearer {credential}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
            "User-Agent": "preflight-watchlist",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = resp.read().decode()
    return json.loads(raw) if raw.strip() else {}


def open_issue(repo: str, report: str, credential: str) -> None:
    """Open one labelled issue for this repo if there is not one already."""
    existing = api("GET", f"/repos/{repo}/issues?state=open&labels={LABEL}", credential)
    title = TITLE.format(repo=repo)
    if any(issue["title"] == title for issue in existing):
        print(f"{repo}: issue already open")
        return
    body = (
        "preflight ran the commands this repository's README documents and a "
        "first-time reader would stop.\n\n"
        f"```\n{scrub(report)}\n```\n\n"
        "This issue closes itself on the next nightly run that passes."
    )
    issue = api("POST", f"/repos/{repo}/issues", credential, {"title": title, "body": body, "labels": [LABEL]})
    print(f"{repo}: opened issue #{issue.get('number')}")


def close_issues(repo: str, credential: str) -> None:
    """Close every open watchlist issue for this repo, with a note."""
    title = TITLE.format(repo=repo)
    for issue in api("GET", f"/repos/{repo}/issues?state=open&labels={LABEL}", credential):
        if issue["title"] != title:
            continue
        api("POST", f"/repos/{repo}/issues/{issue['number']}/comments", credential,
            {"body": "The nightly run passed, so this is closed."})
        api("PATCH", f"/repos/{repo}/issues/{issue['number']}", credential, {"state": "closed"})
        print(f"{repo}: closed issue #{issue['number']}")


def main() -> int:
    """Check every watched repo; return 0 if all pass, 1 if any fails."""
    credential = token()
    if not credential:
        print("No GITHUB_TOKEN or WATCHLIST_TOKEN; cannot open or close issues", file=sys.stderr)
        return 1
    failed = 0
    for repo in repos():
        passed, report = check(repo)
        print(f"{repo}: {'PASS' if passed else 'FAIL'}")
        try:
            if passed:
                close_issues(repo, credential)
            else:
                failed += 1
                open_issue(repo, report, credential)
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as exc:
            # A watched repository needs a credential that can write to it.
            failed += 1
            print(
                f"{repo}: could not update issues ({exc}). If this repository is not "
                "this one, set a WATCHLIST_TOKEN secret with issues: write on it.",
                file=sys.stderr,
            )
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
