# preflight

**Your CI is green and your README is wrong.**

CI runs the commands you configured. Nobody runs the commands you *documented*. So the README rots: a renamed script, a missing install, a port that is already taken, a `python` that should have been `python3`. You find out when a stranger clones the repo and gives up quietly.

preflight copies a repo into a scratch directory, pulls the shell commands out of the README, and runs them in order the way a first-time reader would. It stops where they would stop and tells you what they would have seen.

## Start here, in 60 seconds

```bash
git clone https://github.com/ByteTrooper/preflight && cd preflight
python3 -m preflight check examples/broken-demo   # exits 1 and names the cause
python3 -m preflight check examples/good-demo     # exits 0, nothing to fix
```

Then point it at a repository of your own:

```bash
python3 -m preflight check /path/to/your/repo
```

That is the whole product: it runs what your README documents, in a copy, and stops where a stranger would stop.

## Why this is worth a month

Every portfolio repo, take-home and hackathon submission is read by someone who will run the README once, badly, in a hurry. A green CI badge proves nothing to that person. The gap between "the tests pass on my machine" and "a stranger can start this" is where projects lose credibility, and nothing checks the second thing.

preflight checks the second thing.

## Quickstart

Requires Python 3.10+ and git. No runtime dependencies.

Clone this repository, then from its root:

```bash
python3 -m preflight check examples/good-demo
```

That one passes.

## See it fail

`examples/broken-demo` is a repository whose README documents a run step and never documents the install that would make it work. Checking it exits 1 and prints this, captured from a real run (the scratch directory name changes every time):

```
preflight 0.1.0 - /tmp/preflight-check-zqxee6aq/broken-demo
README: 1 command(s) from the quickstart sections (2 sections in the file)

  FAIL   1  python3 -c "import demoapp; demoapp.main()"                   0.1s

A stranger would stop at step 1 of 1 (section "Run it"): `python3 -c "import demoapp; demoapp.main()"` exited 1 after 0.1s.
  error: ModuleNotFoundError: No module named 'demoapp'
  cause: a Python module is missing; the README's install step does not cover it
```

## Usage

```bash
# check the repo you are standing in
python3 -m preflight check .

# list the commands without running anything
python3 -m preflight check . --list

# only the section a new user reads first
python3 -m preflight check . --section Quickstart

# keep going after a failure, write a report
python3 -m preflight check . --keep-going --markdown preflight-report.md

# run every command, including the usage examples
python3 -m preflight check . --all
```

Flags: `--timeout SECONDS` per command (default 300), `--limit N` commands at most (default 10), `--all` to ignore the quickstart selection, `--allow-remote-installs` to also run `curl ... | sh`, `--in-place` to run in the repo instead of a copy, `--json` for machine output, `--markdown PATH` for a report you can commit.

## How it decides what to run

1. Every fenced block is a candidate: `bash`, `sh`, `shell`, `zsh`, `console`, and untagged blocks whose every meaningful line starts with something that looks like a program. A bare block holding a directory tree or a YAML fragment is ignored.
2. Inside `console` blocks, only lines starting with `$ ` are commands; the rest is output.
3. Lines starting with `#` are comments, not commands. A trailing `\` joins the next line.
4. Each command is tagged with the nearest heading above it, so `--section` can filter.
5. By default only the quickstart runs: sections whose heading says install, setup, getting started or run it, capped at ten commands. A README with none of those falls back to its first block. `--all` runs everything.
6. Commands for another platform, or that need root, or that pipe a downloaded script into a shell, are skipped and listed with the reason. They never count as failures.
7. Commands run with `bash -lc` in the scratch copy, with `CI=1` and `PREFLIGHT=1` set, and the first failure stops the run unless `--keep-going` is passed.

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

## Use it from Claude Code

The same checker is packaged as a Claude Code skill in [`skills/preflight`](skills/preflight). Drop that folder into `~/.claude/skills/` (or `.claude/skills/` inside a project) and ask Claude to check a repository's README: it runs the bundled checker with no install step and no network. The skill's copy of the package is generated by `scripts/build_skill.py`, and `tests/test_skill_bundle.py` fails when the two drift apart, so they cannot silently disagree.

## Tests

```bash
python3 -m pip install pytest
python3 -m pytest -q
```

## Status

Early, and honest about it. What works today:

- Parse shell commands out of a README, tagged or untagged, with the section each came from.
- Copy the repo to a scratch directory, so a check never touches your working tree, and run the quickstart commands in order.
- Skip what cannot run here, and say why, instead of blaming the README.
- Per-step timing, exit code, captured output, and a plain-English cause line.
- A human summary, `--json` for machines, and `--markdown` for a report you can commit.

Next: [docs/lifecycle.md](docs/lifecycle.md) maps the eight stages of the build to artifacts, and [docs/research/readme-failures.md](docs/research/readme-failures.md) records what 28 real READMEs actually do.

## License

MIT.
