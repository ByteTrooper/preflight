# Codex evidence pack

The challenge asks for the project's stages and the models used. This pack is the stage-by-stage record, built only from things you can open: commits in this repository, workflow runs on GitHub, and the released tag. Every row cites one of those.

## What this pack does not contain, and why

Per-session Codex prompts, the model behind each session, and the reasoning effort chosen turn by turn were **not retained**. Codex CLI keeps that history on the developer's own machine, and it was not available when this pack was written. So the last column records the effort policy that was written down during the build (`docs/lifecycle.md`, commit `6352bed`, 10 Dec) and says "not retained" where a per-session record would go. No prompt is reconstructed from memory, and no model is named that cannot be shown.

## Check any row in under a minute

- Commits: `git log --oneline` in a clone of this repository.
- Runs: open the run link. The workflow files are in `.github/workflows/`.
- Tests: `python3 -m pip install pytest && python3 -m pytest -q` (48 tests).
- The release: `git clone --branch v0.1.0 https://github.com/ByteTrooper/preflight.git`, then run the two commands in the release notes.

## Stages

| Stage | What was actually done | Where you can check it | Model and reasoning effort |
| --- | --- | --- | --- |
| Understand | 20 of the author's own repositories cloned and checked on 23 Dec 2026: 12 executed, 8 passed, 4 failed, 6 not run with the reason recorded for each. Earlier pass: 19 well-known external READMEs fetched and parsed but not run, because they belong to other people | `docs/evidence/repos-2026-12-23.md` and `repos-2026-12-23.json`; `docs/research/readme-failures.md`; commits `6352bed`, `36dff78`, `0f5b8cb` | Policy: high reasoning. Per-session record: not retained |
| Plan | Six milestones with acceptance criteria that can be checked without reading the implementation, written before the code | `docs/plan.md`; commit `6352bed` | Policy: high reasoning. Per-session record: not retained |
| Build | The parser, runner, verdict, policy and CLI; 1,543 lines including tests, standard library only | commits `7943324`, `ba66690`, `b149e0a`, `e147c1d`, `f3baa40`, `7b7ae42` | Policy: medium, tests first for parser edge cases. Per-session record: not retained |
| Test | 48 tests across seven files, green on Python 3.10 and 3.12 in CI | `tests/`; run [49475060644](https://github.com/ByteTrooper/preflight/actions/runs/49475060644) | Policy: medium. Per-session record: not retained |
| Review | One change landed through a pull request with a Codex review requested on it. The review raised three findings (a token that cannot write to other repositories, credentials reaching the checked repository's environment, unhandled subprocess timeouts) and all three were fixed in the same PR before merge | PR #1 | Codex review, security lens on the runner. Per-session record: not retained |
| Document | README that preflight checks on itself, AGENTS.md, and `docs/` | `README.md`, `AGENTS.md`; nightly self-check run [49670752605](https://github.com/ByteTrooper/preflight/actions/runs/49670752605) | Policy: low for doc regeneration. Per-session record: not retained |
| Ship | A composite action proven in CI, and a tagged release verified from a fresh clone | `action.yml`; run [49475060594](https://github.com/ByteTrooper/preflight/actions/runs/49475060594); [releases/tag/v0.1.0](https://github.com/ByteTrooper/preflight/releases/tag/v0.1.0) | Policy: medium. Per-session record: not retained |
| Automate | A nightly workflow that checks the repositories in `watchlist.yml` and keeps one issue per repository that fails; first dispatch run passed on this repository | `watchlist.yml`, `.github/workflows/watchlist.yml`, `scripts/watchlist_check.py`; run [49715173070](https://github.com/ByteTrooper/preflight/actions/runs/49715173070) | Policy: low, cheap model, no human in the loop. Per-session record: not retained |

## Commit log

```
6352bed docs: state the thesis, the eight stages, and the plan
7943324 feat: extract documented commands from a README
ba66690 feat: run commands in a scratch copy and report where a stranger stops
470cd34 ci: unit tests on 3.10 and 3.12, nightly self-check
36dff78 feat: read commands from untagged fences, and record what real READMEs do
b149e0a feat: skip commands that cannot or should not run here, and say so
e147c1d feat: run the quickstart, not every example in the file
f3baa40 feat: name the likely cause, and ship a composite action
10790a1 ci: prove the action works by using it on this repo
7b7ae42 fix: make our own README pass our own check
ca74832 docs: state each stage as it is, not as planned
016016e docs: mark the evidence pack as not written yet
1a0cf1d ci: watch a list of repos nightly and keep one issue per failure
e4926d5 ci: run the watchlist check nightly and on demand
4e728b7 ci: check the watchlist and keep one issue per failure
a368174 docs: add the Codex evidence pack
51b5fbf fix: keep credentials out of the checked repo and handle timeouts
49be406 docs: say which repositories this token can write to
bdd9ec8 docs: record what the Codex review found and what was fixed
2b6919c Merge pull request #1 from ByteTrooper/watchlist-automate
```
