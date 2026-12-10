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

## Second pass: 19 READMEs I did not write

Fetched `README.md` from the default branch of 19 well-known projects (click, flask, requests, httpx, fastapi, pydantic, rich, uv, ollama, fastmcp, the MCP python-sdk, openai-python, httpie, bat, vite, tailwind, deno, playwright, poetry). No cloning and no execution: these are other people's repositories, so this pass measures what preflight can *read*, not what happens when it runs their install scripts.

| Repo | Commands found | What it shows |
| --- | --- | --- |
| sharkdp/bat | 99 | A README full of usage examples is not a quickstart. Running all 99 would be nonsense. |
| astral-sh/uv | 24 | Two installers (`curl \| sh`, `powershell`), then real commands. |
| microsoft/playwright | 19 | Node installs plus `npx playwright install`, which downloads browsers. |
| ollama/ollama | 9 | One install line repeated per platform, then usage. |
| fastapi, rich, httpx, httpie, openai-python, requests, deno, mcp-sdk | 1-4 | Small, honest quickstarts. |
| pydantic, poetry, vite, tailwind | 0 | The README is a signpost to a docs site, not instructions. |

Four of nineteen yielded nothing, and that is not a defect: for a mature project the README's job is to point at the docs. preflight has to say "nothing runnable found here" without implying the project is broken.

## Classes added by the second pass

7. **Signpost READMEs** (4/19). No quickstart at all. Report as information, never as a failure.
8. **Example-heavy READMEs** (bat, 99). Usage examples outnumber setup commands. The default has to be the quickstart path, not every command in the file; `--all` for the curious.
9. **Platform-specific blocks** (uv, ollama, deno, playwright). `powershell`, `irm`, `brew`, `apt` will fail here for reasons that have nothing to do with the README.
10. **Remote install scripts** (`curl ... | sh`). Running these is a security decision, not a correctness check.

## What changed in the code

`preflight/policy.py` decides what to run and says why not. Commands for another platform or that need root are skipped, and so are commands that pipe a downloaded script into a shell unless `--allow-remote-installs` is passed. Skipped steps print as `SKIP` with the reason, do not count as failures, and appear in the JSON and markdown reports. A README whose every command is skipped reports "nothing runnable here" and exits 0, because that is not the README's fault.

Classes 7 and 8 are handled by `preflight/select.py`: by default preflight runs the quickstart sections (install, setup, getting started, run it), capped at ten commands, and falls back to the first block when no heading reads like a quickstart. `--all` runs everything. On bat that turns 99 commands into 1; on uv, 24 into 5.
