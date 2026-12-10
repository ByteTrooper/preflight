# Plan

Written before the code, kept honest afterwards. Each milestone has acceptance criteria that can be checked without reading the implementation.

## M1 - Read the README (done)

Find the commands a reader would run.

- Shell fences in `bash`, `sh`, `shell`, `zsh`, `console` are candidates.
- In `console` blocks, only `$ ` lines are commands.
- Comments skipped, backslash continuations joined.
- Each command knows its section.
- **Acceptance**: the parser test suite covers all four cases and passes on a README containing a JSON block, a console block with output, and a multi-line docker command.

## M2 - Run them somewhere safe (done)

- The repo is copied to a temp directory, without `.git`, `.venv`, `node_modules`.
- Each command runs through `bash -lc` with a timeout and `CI=1`.
- A failure is data, not an exception: exit code, output, duration, timeout flag.
- **Acceptance**: tests cover success, silent failure, loud failure, timeout, and that a copy drops `.git`.

## M3 - Say what a stranger would see (done)

- One paragraph naming the step, the command, and the first error line.
- `--json` for machines, `--markdown` for a committed report.
- **Acceptance**: the summary for a failing repo names `step N of M` and includes the error text.

## M4 - Run on real repositories (started 10 Dec)

- `preflight check` against 20 public repos; every failure triaged as "README is wrong" or "preflight is wrong".
- A `docs/research/readme-failures.md` table with the class of each failure.
- **Progress**: 9 own repos parsed (9/9 after handling untagged fences, was 4/9) plus 19 external READMEs read without execution. Ten failure classes named in `docs/research/readme-failures.md`, all ten handled in code: untagged fences, platform skips, remote-install skips, and a quickstart selector that turns bat's 99 commands into 1.
- **Acceptance**: at least five distinct failure classes documented, each with a link to the repo and the command.

## M5 - Ship it

- Tag `v0.1.0`, a release page with the quickstart, a GitHub Action a stranger can paste into their repo.
- **Acceptance**: a fresh clone of the tagged release runs the quickstart with no edits.

## M6 - Automate it

- `watchlist.yml` lists repos to check nightly; the workflow opens one issue per new failure and closes it when the repo passes again.
- **Acceptance**: a deliberately broken test repo in the watchlist produces an issue, and the issue closes after the fix.

## Explicitly out of scope for month one

Hosted accounts, a database, a queue, a web dashboard with login. The demo is the CLI, a report page, and the Action.
