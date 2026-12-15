# The eight stages

The challenge asks for a project taken through all eight stages: Understand, Plan, Build, Test, Review, Document, Ship, Automate. This file is the map: what the stage means here, the artifact that proves it, how Codex is used, and, where a stage is not finished, what is still missing. The evidence pack in `docs/evidence/` will carry the receipts; it is not written yet.

| Stage | What it means for preflight | Artifact that proves it | How Codex is used |
| --- | --- | --- | --- |
| Understand | Find out how READMEs actually break before designing anything | `docs/research/readme-failures.md` - 9 of my own repos checked by running them, plus 19 external READMEs parsed but not run. Running 30 repos end to end is the next step. | Read-only discovery across cloned repos; exec plan mode, high reasoning |
| Plan | Decide the smallest thing that is still honest | `docs/plan.md` - milestones with acceptance criteria, written before code | Plan mode; the plan is reviewed and edited by hand before Build |
| Build | The checker itself | `preflight/` package, one commit per milestone | CLI agent, medium reasoning; tests first for parser edge cases |
| Test | Prove the parser and runner on hostile input | `tests/`, seven files, green in CI on Python 3.10 and 3.12. No coverage report is generated yet. | Tests written before implementation; `pytest -q` in the loop |
| Review | Someone other than the author reads the diff | Not yet. Every commit so far went straight to main, so there are no pull requests and no review threads to point at. Planned: one PR per change with `@codex review`, findings triaged in the thread. | Codex review on every PR, security lens on the runner |
| Document | A stranger can use it without asking | README quickstart that preflight itself checks, `docs/`, AGENTS.md | `/init` then hand-edited; docs regenerated when behavior changes |
| Ship | It runs somewhere other than the laptop | `action.yml`, proven by `.github/workflows/action-selftest.yml`. Not yet: a tagged release, a live report page. | Codex CLI in CI (`codex exec`) for the nightly run |
| Automate | It runs without a human | `self-check.yml` runs nightly on a schedule and checks this repo. Not yet: `watchlist.yml`, and a workflow that opens an issue when a watched repo starts failing. | Scheduled task + GitHub Actions; low reasoning, cheap model, no human in the loop |

## Model and reasoning-effort policy

Written down so the choices are deliberate rather than habitual, and so the evidence pack can show them.

- **High reasoning**: Understand and Plan, and any change to `runner.py` (process control, timeouts, quoting). Wrong here is expensive and invisible.
- **Medium**: Build and Test for the parser and report code; most PR review.
- **Low**: mechanical edits, renames, changelog and doc regeneration, the nightly automation's own summaries.
- **Escalate** when a task fails twice: the third attempt runs at the next effort up, with the failure output in the prompt.

## Not in scope

A hosted service with accounts, a database, and a queue. preflight is a CLI and a workflow; the demo is the CLI and a static report page.
