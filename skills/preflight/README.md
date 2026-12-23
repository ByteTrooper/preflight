# preflight, as a Claude Code skill

This folder is the Claude Code packaging of [preflight](https://github.com/ByteTrooper/preflight): it lets an agent check whether a repository's README actually works, the way a first-time reader would experience it.

The checker copies the repository to a scratch directory, pulls the shell commands out of the README, and runs them in order. It stops where a reader would stop and says what they would have seen.

## Install

Drop this folder in, with no other setup:

- personal: `~/.claude/skills/preflight/`
- project: `<your repo>/.claude/skills/preflight/`

```bash
# from a clone of the preflight repository
mkdir -p ~/.claude/skills
cp -R skills/preflight ~/.claude/skills/preflight
```

Then ask Claude to check a repository's README, or run it yourself:

```bash
python3 ~/.claude/skills/preflight/scripts/check.py .
```

Requirements: Python 3.10+ and git. The checker uses the standard library only, so there is nothing to pip install and nothing to fetch at run time.

## What is in here

| Path | What it is |
| --- | --- |
| `SKILL.md` | What the agent reads: when to run it, how, and how to report the result |
| `scripts/check.py` | The entry point; forwards its arguments to the bundled checker |
| `scripts/preflight/` | The checker itself, copied from the repository's `preflight/` package |
| `demo/run.sh` | Checks a repository whose README is broken in one real way, then checks it again after the fix |
| `demo/stranger-demo/` | That repository: a README that names `tools/serve.py` while the file is `tools/server.py` |
| `demo/expected-output.txt` | Captured output of a real demo run |

## The demo

```bash
bash demo/run.sh
```

The demo repository's quickstart names a file the repository does not have, which is what a renamed script looks like from the outside. The first check exits 1 and names the step, the command, the error and the cause. The script then applies the one-line fix to a scratch copy and checks again: it exits 0. Nothing in the demo repository is modified.

## Keeping the bundle in sync

`scripts/preflight/` is a copy of the package at the repository root, and is never edited by hand. From the repository root:

```bash
python3 scripts/build_skill.py           # copy the package into the skill folder
python3 scripts/build_skill.py --check   # fail if the copy has drifted
```

`tests/test_skill_bundle.py` runs the `--check` mode, so a change to the checker that is not copied into the skill fails CI instead of shipping a stale skill.

## Limits

Same as the tool: see "What it cannot tell you" in `SKILL.md`, and `docs/evidence/repos-2026-12-23.md` in the repository for what it found across 20 real repositories, including the six it could not judge and why.

## License

MIT, the same as the tool.
