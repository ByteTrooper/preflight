# The eight stages

The challenge asks for a project taken through all eight stages: Understand, Plan, Build, Test, Review, Document, Ship, Automate. This file is the map: what the stage means here, the artifact that proves it, and how Codex is used. Every row now names something you can open. The receipts are in `docs/evidence/`, and the one place the tool itself is used on real repositories is `docs/evidence/repos-2026-12-23.md`.

| Stage | What it means for preflight | Artifact that proves it | How Codex is used |
| --- | --- | --- | --- |
| Understand | Find out how READMEs actually break before designing anything | `docs/research/readme-failures.md` - 9 of my own repos checked by hand; `docs/evidence/repos-2026-12-23.md` - 20 of my own repos checked with the tool itself, 12 executed, 8 passed, 4 failed, 6 not run with the reason recorded; 19 external READMEs parsed but not run | Read-only discovery across cloned repos; exec plan mode, high reasoning |
| Plan | Decide the smallest thing that is still honest | `docs/plan.md` - milestones with acceptance criteria, written before code | Plan mode; the plan is reviewed and edited by hand before Build |
| Build | The checker itself | `preflight/` package, one commit per milestone | CLI agent, medium reasoning; tests first for parser edge cases |
| Test | Prove the parser and runner on hostile input | `tests/`, 48 tests across seven files, green in CI on Python 3.10 and 3.12, coverage reported in CI and gated at 90% (93% on 24 Dec) | Tests written before implementation; `pytest -q` in the loop |
| Review | Someone other than the author reads the diff | Two pull requests, both with a Codex review and the findings fixed before merge: PR #1 (a token that could not write to other repositories, credentials reaching the checked repository's environment, unhandled subprocess timeouts) and PR #2 (packaging the checker as a Claude Code skill). Threads: `pull/1`, `pull/2` | Codex review on every PR, security lens on the runner |
| Document | A stranger can use it without asking | README quickstart that preflight itself checks, `docs/`, AGENTS.md | `/init` then hand-edited; docs regenerated when behavior changes |
| Ship | It runs somewhere other than the laptop | `action.yml`, proven by `.github/workflows/action-selftest.yml`; tagged release `v0.1.0` (16 Dec) verified from a fresh clone | Codex CLI in CI (`codex exec`) for the nightly run |
| Automate | It runs without a human | `self-check.yml` runs nightly and checks this repo; `watchlist.yml` checks every repository listed in `watchlist.yml` and keeps one issue per failing repository, opened and closed automatically | Scheduled task + GitHub Actions; low reasoning, cheap model, no human in the loop |

## Model and reasoning-effort policy

Written down so the choices are deliberate rather than habitual, and so the evidence pack can show them.

- **High reasoning**: Understand and Plan, and any change to `runner.py` (process control, timeouts, quoting). Wrong here is expensive and invisible.
- **Medium**: Build and Test for the parser and report code; most PR review.
- **Low**: mechanical edits, renames, changelog and doc regeneration, the nightly automation's own summaries.
- **Escalate** when a task fails twice: the third attempt runs at the next effort up, with the failure output in the prompt.

## Not in scope

A hosted service with accounts, a database, and a queue. preflight is a CLI and a workflow; the demo is the CLI and a static report page.
