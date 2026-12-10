# The eight stages

The challenge asks for a project taken through all eight stages: Understand, Plan, Build, Test, Review, Document, Ship, Automate. This file is the map: what the stage means here, which artifact proves it, and how Codex is used in it. The evidence pack in `docs/evidence/` carries the receipts.

| Stage | What it means for preflight | Artifact that proves it | How Codex is used |
| --- | --- | --- | --- |
| Understand | Find out how READMEs actually break before designing anything | `docs/research/readme-failures.md` - 30 real repos, the command that failed, the class of failure | Read-only discovery across cloned repos; exec plan mode, high reasoning |
| Plan | Decide the smallest thing that is still honest | `docs/plan.md` - milestones with acceptance criteria, written before code | Plan mode; the plan is reviewed and edited by hand before Build |
| Build | The checker itself | `preflight/` package, one commit per milestone | CLI agent, medium reasoning; tests first for parser edge cases |
| Test | Prove the parser and runner on hostile input | `tests/`, coverage report, fixtures for console blocks, continuations, timeouts | Tests written before implementation; `pytest -q` in the loop |
| Review | Someone other than the author reads the diff | PRs with `@codex review`, every finding triaged in the PR thread | Codex review on every PR, security lens on the runner |
| Document | A stranger can use it without asking | README quickstart that preflight itself checks, `docs/`, AGENTS.md | `/init` then hand-edited; docs regenerated when behavior changes |
| Ship | It runs somewhere other than the laptop | `action.yml` a stranger can paste in, tagged release, live report page | Codex CLI in CI (`codex exec`) for the nightly run |
| Automate | It runs without a human | Nightly workflow that checks the repos listed in `watchlist.yml` and opens an issue on a new failure | Scheduled task + GitHub Actions; low reasoning, cheap model, no human in the loop |

## Model and reasoning-effort policy

Written down so the choices are deliberate rather than habitual, and so the evidence pack can show them.

- **High reasoning**: Understand and Plan, and any change to `runner.py` (process control, timeouts, quoting). Wrong here is expensive and invisible.
- **Medium**: Build and Test for the parser and report code; most PR review.
- **Low**: mechanical edits, renames, changelog and doc regeneration, the nightly automation's own summaries.
- **Escalate** when a task fails twice: the third attempt runs at the next effort up, with the failure output in the prompt.

## Not in scope

A hosted service with accounts, a database, and a queue. preflight is a CLI and a workflow; the demo is the CLI and a static report page.
