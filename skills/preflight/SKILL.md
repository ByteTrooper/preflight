---
name: preflight
description: Check whether a repository's README actually works, the way a first-time reader would experience it. Use when someone asks if their project can be set up from its docs, before sharing, submitting or publishing a repository (portfolio, take-home, hackathon, open source), after renaming a script or changing install steps, when reviewing someone else's repo, or when CI is green but a new reader still cannot start the project. Runs the commands a README documents in a scratch copy and reports the first step where a stranger would give up, with the error and a plain-English cause.
---

# preflight

Run the commands a README documents, in the order it documents them, inside a throwaway copy of the repository, and report the first step where a first-time reader would give up.

CI runs the commands you configured. Nobody runs the commands you documented. That gap is what this checks.

## When to use it

- "Does my README work?" "Could someone actually run this?" "Is my setup documented?"
- Before sharing, submitting or publishing a repo: a portfolio project, a take-home, a hackathon entry, an open-source release.
- After renaming a script, moving a file, changing a port, adding an install step or editing the quickstart.
- When reviewing someone else's repository and you want to know whether it starts.
- When CI is green but the project is still hard for a stranger to start.

Not for judging code quality, running the test suite (that is CI's job), or anything that needs credentials or network installs. Those are skipped and listed, never counted as failures.

## Run it

The scripts live next to this file. Resolve the skill directory once per session:

```bash
SKILL_DIR="${CLAUDE_SKILL_DIR:-$HOME/.claude/skills/preflight}"
```

Then, from the repository you want to check:

```bash
python3 "$SKILL_DIR/scripts/check.py" .
```

Requirements: Python 3.10+ and git. Nothing to install, no network, no configuration. Exit code 0 means the documented path works (or the README documents nothing runnable), 1 means a reader would get stuck, 2 means there is no README.

To check another repository, pass its path: `python3 "$SKILL_DIR/scripts/check.py" ../some-repo`.

## Read the result

A passing run looks like this:

```
preflight 0.1.0 - /tmp/preflight-check-ab12cd/good-demo
README: 1 command(s) from the quickstart sections (2 sections in the file)

  PASS   1  python3 -c "print('good-demo: the README works')"            0.1s
```

A failing run adds one paragraph naming the step, the command, the first error line, and a plain-English cause:

```
A stranger would stop at step 1 of 1 (section "Run it"): `python3 -c "import demoapp; demoapp.main()"` exited 1 after 0.1s.
  error: ModuleNotFoundError: No module named 'demoapp'
  cause: a Python module is missing; the README's install step does not cover it
```

`SKIP` lines are commands preflight chose not to run (another platform, needs root, pipes a remote install script). They are neither failures nor passes. A `note:` line counts commands left out because only the quickstart runs by default.

## Report it

Give the verdict in one line, then what a reader would hit:

> README check: a stranger would stop at step 1 of 1 (section "Run it"). `python3 -c "import demoapp; demoapp.main()"` fails with `ModuleNotFoundError: No module named 'demoapp'`, because the README never says how the package gets on the path. An Install section with `pip install -e .` before the run step fixes it.

Then say what was not checked: skipped commands and the limits below. Never present a pass as proof that the project works, only that the documented path runs.

## Useful flags

```bash
# see what it would run, without running anything
python3 "$SKILL_DIR/scripts/check.py" . --list

# keep going after the first failure, to see every break
python3 "$SKILL_DIR/scripts/check.py" . --keep-going

# run every command in the README, not just the quickstart
python3 "$SKILL_DIR/scripts/check.py" . --all

# only one section, for example after editing the install steps
python3 "$SKILL_DIR/scripts/check.py" . --section Install

# machine-readable output, and a report you can commit
python3 "$SKILL_DIR/scripts/check.py" . --json
python3 "$SKILL_DIR/scripts/check.py" . --markdown preflight-report.md
```

Other flags: `--timeout SECONDS` per command (default 300), `--limit N` commands at most (default 10), `--allow-remote-installs` to also run `curl ... | sh`, `--in-place` to run in the repository itself instead of a copy.

Run it on a copy (the default). `--in-place` runs a README's commands in the user's working tree, which is only for a repository they do not mind changing.

## What it cannot tell you

Say these out loud when they matter, instead of implying a clean bill:

- A README whose first command starts a server that never returns is not judged: the run times out, and the timeout says more about the tool than about the README.
- A quickstart that begins with `git clone ... && cd ...` passes without proving anything about this repository.
- Install steps that need the network, a virtualenv, root or an API key are skipped or out of scope, so a first pass may stop before the interesting command.
- A pass means the documented commands ran. It does not mean the app is correct, complete or pleasant to use.
- "Nothing runnable found" is a finding about the README, not a pass.

## Demo

`demo/run.sh` shows it catching a real break: a README that names `tools/serve.py` while the repository has `tools/server.py`. The script checks the broken repository (expects exit 1), applies the one-line fix in a scratch copy, and checks again (expects exit 0).

```bash
bash "$SKILL_DIR/demo/run.sh"
```

The captured output of a real run is in `demo/expected-output.txt`.

## Where the rest lives

The full tool, its tests, the GitHub Action, the nightly watchlist and the evidence from 20 of the author's own repositories are at https://github.com/ByteTrooper/preflight. The `README.md` in this folder covers installation and how the bundled copy of the checker is kept in sync.
