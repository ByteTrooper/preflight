"""Check every repository on the watchlist and keep one issue per failure.

Run by .github/workflows/watchlist.yml. Clones each watched repository into a
scratch directory, runs preflight against it, then opens or closes an issue
depending on the result. Needs GITHUB_TOKEN with issues: write.

Exits 0 when every watched repository passes, 1 when any of them fails, so the
workflow run itself shows the same answer as the issues.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WATCHLIST = ROOT / "watchlist.yml"
LABEL = "watchlist"
TITLE = "[watchlist] {repo}: README check failing"
API = "https://api.github.com"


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
        clone = subprocess.run(
            ["git", "clone", "--depth", "1", f"https://github.com/{repo}.git", str(target)],
            capture_output=True, text=True, timeout=300,
        )
        if clone.returncode != 0:
            return False, f"Could not clone {repo}:\n\n```\n{clone.stderr.strip()[:1500]}\n```"
        run = subprocess.run(
            [sys.executable, "-m", "preflight", "check", str(target)],
            capture_output=True, text=True, timeout=1800, cwd=ROOT,
        )
        body = (run.stdout + run.stderr).strip()
        return run.returncode == 0, body[-6000:]


def api(method: str, path: str, token: str, payload: dict | None = None):
    """Call the GitHub REST API and return the decoded JSON body."""
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        API + path, data=data, method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
            "User-Agent": "preflight-watchlist",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = resp.read().decode()
    return json.loads(raw) if raw.strip() else {}


def open_issue(repo: str, report: str, token: str) -> None:
    """Open one labelled issue for this repo if there is not one already."""
    existing = api("GET", f"/repos/{repo}/issues?state=open&labels={LABEL}", token)
    title = TITLE.format(repo=repo)
    if any(issue["title"] == title for issue in existing):
        print(f"{repo}: issue already open")
        return
    body = (
        "preflight ran the commands this repository's README documents and a "
        "first-time reader would stop.\n\n"
        f"```\n{report}\n```\n\n"
        "This issue closes itself on the next nightly run that passes."
    )
    issue = api("POST", f"/repos/{repo}/issues", token, {"title": title, "body": body, "labels": [LABEL]})
    print(f"{repo}: opened issue #{issue.get('number')}")


def close_issues(repo: str, token: str) -> None:
    """Close every open watchlist issue for this repo, with a note."""
    title = TITLE.format(repo=repo)
    for issue in api("GET", f"/repos/{repo}/issues?state=open&labels={LABEL}", token):
        if issue["title"] != title:
            continue
        api("POST", f"/repos/{repo}/issues/{issue['number']}/comments", token,
            {"body": "The nightly run passed, so this is closed."})
        api("PATCH", f"/repos/{repo}/issues/{issue['number']}", token, {"state": "closed"})
        print(f"{repo}: closed issue #{issue['number']}")


def main() -> int:
    """Check every watched repo; return 0 if all pass, 1 if any fails."""
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if not token:
        print("GITHUB_TOKEN is not set; cannot open or close issues", file=sys.stderr)
        return 1
    failed = 0
    for repo in repos():
        passed, report = check(repo)
        print(f"{repo}: {'PASS' if passed else 'FAIL'}")
        if passed:
            close_issues(repo, token)
        else:
            failed += 1
            open_issue(repo, report, token)
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
