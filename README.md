# preflight

**Your CI is green and your README is wrong.**

CI runs the commands you configured. Nobody runs the commands you *documented*. So the README rots: a renamed script, a missing `npm install`, a port that is already taken, a `python` that should have been `python3`. You find out when a stranger clones the repo and gives up quietly.

preflight clones a repo into a scratch directory, pulls the shell commands out of the README, and runs them in order the way a first-time reader would. It stops where they would stop and tells you what they would have seen.

```
$ python -m preflight check .
preflight 0.1.0 - /tmp/preflight-check-8f3a1c
README: 4 commands in 2 sections

  PASS  1  python3 -m venv .venv                        0.9s
  PASS  2  .venv/bin/pip install -e .                   6.1s
  FAIL  3  uvicorn app:main --port 8000                 0.4s

A stranger would stop at step 3 of 4 (section "Run it"): `uvicorn app:main --port 8000`
exited 1 after 0.4s.
  error: No module named uvicorn
  fix:   the README installs with `pip install -e .`, which does not pull the `serve` extra.
```

## Why this is worth a month

Every portfolio repo, take-home and hackathon submission is read by someone who will run the README once, badly, in a hurry. A green CI badge proves nothing to that person. The gap between "the tests pass on my machine" and "a stranger can start this" is exactly where projects lose credibility, and nobody has a tool that checks the second thing.

preflight checks the second thing.

## Status

Early. What works today:

- Parse shell commands out of fenced blocks in a README, with the section each came from.
- Copy the repo to a scratch directory (your working tree is never touched) and run the commands in order.
- Per-step timing, exit code, and captured output; stop at the first failure or keep going.
- A human summary, `--json` for machines, and `--markdown` for a report you can commit.

Next: see [docs/lifecycle.md](docs/lifecycle.md) for the eight stages and what lands in each.

## Quickstart

Requires Python 3.10+ and git. No dependencies.

```bash
git clone https://github.com/ByteTrooper/preflight
cd preflight
python3 -m preflight check .
```

## Usage

```bash
# check the repo you are standing in
python3 -m preflight check .

# list the commands without running anything
python3 -m preflight check . --list

# only the section a new user reads first
python3 -m preflight check . --section "Quickstart"

# keep going after a failure, write a report
python3 -m preflight check . --keep-going --markdown preflight-report.md

# run every command, including the 40 usage examples
python3 -m preflight check . --all
```

Flags: `--timeout SECONDS` per command (default 300), `--limit N` commands at most (default 10), `--all` to ignore the quickstart selection, `--allow-remote-installs` to also run `curl ... | sh`, `--in-place` to run in the repo instead of a copy, `--json` for machine output.

## How it decides what to run

1. Every fenced block tagged `bash`, `sh`, `shell`, `zsh` or `console` is a candidate.
2. Inside `console` blocks, only lines starting with `$ ` are commands; the rest is treated as output.
3. Lines starting with `#` are comments, not commands. A trailing `\` joins the next line.
4. Each command is tagged with the nearest heading above it, so `--section` can filter.
5. By default only the quickstart runs: sections whose heading says install, setup, getting started or run it, capped at ten commands. A README with none of those falls back to its first block. `--all` runs everything.
6. Commands for another platform, or that need root, or that pipe a downloaded script into a shell, are skipped and listed with the reason. They never count as failures.
7. Commands run with `bash -lc` in the scratch copy, with `CI=1` and `PREFLIGHT=1` set.

## Use it in CI

```yaml
- uses: actions/checkout@v4
- uses: ByteTrooper/preflight@main
  with:
    section: Quickstart   # optional
    markdown: preflight-report.md
- uses: actions/upload-artifact@v4
  if: always()
  with:
    name: preflight-report
    path: preflight-report.md
```

The action exits non-zero when a documented command fails, so the job goes red exactly where a new reader would give up. Skipped commands never fail the build.

## Tests

```bash
python3 -m pytest -q
```

## License

MIT.
