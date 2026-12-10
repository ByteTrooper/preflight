# How READMEs actually break

Working notes for the Understand stage. Started 10 Dec 2026. The sample is nine of my own public repos (`git clone --depth 1`), which is small and biased: they are written by one person. Expanding to 30 repos across other authors is the next step and the table will change.

## What the first pass found

| # | Repo | What preflight saw | Class |
| --- | --- | --- | --- |
| 1 | ghosted | Commands in unlabeled fences: the README has twelve ``` blocks, none tagged `bash` | Untagged fences |
| 2 | mcp-bouncer | Same: `bash run.sh --ui` sits in a bare ``` block | Untagged fences |
| 3 | stream-tts-chunker | Same, plus the only runnable line is `pip install pytest` | Untagged fences |
| 4 | transcript-pii-redactor | Same | Untagged fences |
| 5 | conversation-memory-window | Same | Untagged fences |
| 6 | llm-fallback-router | Same | Untagged fences |
| 7 | audio-jitter-buffer | Parsed, five commands, but three of them are demo invocations that depend on `pip install -e .` from an earlier section | Section ordering |
| 8 | latency-budget-tracker | Parsed; `pip install -e .` then a demo that writes `turns.jsonl` which a later command reads | Implicit state between commands |
| 9 | turntrace | Parsed; every command carries a trailing `# comment`, and `npm start` serves forever | Long-running command |

## What this changed in the code

Before the pass, five of nine repos produced "no runnable commands", because the parser only trusted fences tagged `bash`/`sh`/`console`. Untagged fences turned out to be the common case, so the parser now reads them, but only when every meaningful line starts with something that looks like a program (`COMMAND_HEADS`) or a `$` prompt. A bare block holding a directory tree or a YAML fragment is still ignored. Two tests pin the behaviour: one untagged block with commands is parsed, one with a tree is not.

Parsing coverage on the same nine repos went from 4/9 to 9/9.

## Classes to design for next

1. **Untagged fences** (6/9). Handled.
2. **Section ordering**: a command in "CLI" assumes the "Install" command ran first. Running everything in document order is right; offering `--section` alone can produce false failures.
3. **Implicit state**: command 2 reads a file command 1 wrote. Works in document order, breaks if a reader skips a step. Worth naming in the report: "this command needed `turns.jsonl`, which step 2 wrote".
4. **Long-running commands**: `npm start` never exits. A dev server is not a failure. preflight needs to know the difference between "still running after N seconds" and "hung", probably by treating a timeout with listening output as `serve` rather than `fail`.
5. **Environment, not README**: `python` vs `python3`, a missing tool, a global install that the checker's machine allows but a reader's does not. A 127 should read "not installed here" rather than "your README is broken".
6. **Global installs**: `pip install pytest` mutates the checker's environment. A container per run is the honest fix, and it is also the biggest piece of engineering in month one.

## Next pass

- 21 more repos, at least half not written by me, weighted toward projects with a quickstart a stranger would try.
- Record, for each: the command, the exit code, and whether the cause was the README, the environment, or preflight.
- Anything that turns out to be preflight's fault gets a test before it gets a fix.
