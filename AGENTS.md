# AGENTS.md

Guidance for Codex (and any other agent) working in this repository. Keep it short and true; add a rule only after the same mistake happens twice.

## What this repo is

`preflight` checks whether a repository's README actually works: it extracts the documented shell commands, runs them in a scratch copy of the repo, and reports the first place a new user would get stuck.

## Layout

- `preflight/` - the package. `readme_parse.py` finds commands, `runner.py` executes them, `verdict.py` builds the report, `cli.py` is the entry point.
- `tests/` - pytest. `tests/fixtures/` holds tiny fake repos used by the tests.
- `docs/lifecycle.md` - the eight challenge stages and the artifact that proves each one.
- `docs/evidence/` - where the Codex evidence pack goes (models, reasoning effort, prompts that mattered). Not written yet.

## Commands

- Test: `python3 -m pytest -q`
- Run: `python3 -m preflight check .`
- Lint (when added): `ruff check .`

## Conventions

- Standard library only in `preflight/`. A checker that needs `pip install` to check `pip install` is a joke.
- Python 3.10+; no `match` on 3.9, no `tomllib`.
- Every public function gets a docstring that says what it returns, not what it does.
- Tests must not touch the network and must finish in under two seconds.
- Reports are data: `verdict.py` returns structures, `cli.py` decides how to print them.

## Do not

- Never run extracted commands in the user's working tree by default. Copy first; `--in-place` is opt-in.
- Never print or log the contents of `~/.vault` or any environment variable that looks like a credential.
- Do not add a dependency for something the standard library already does.
- Do not commit generated reports (`*-report.md`) or `.venv/`.

## Done means

- `python3 -m pytest -q` passes from a fresh clone.
- `python3 -m preflight check .` passes on this repo, in a copy, with no network.
- The change is described in one line in the commit subject, imperative mood.
