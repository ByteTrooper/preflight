# The demo

`stranger-demo` is a small repository whose README is broken in one real way: its quickstart runs `python3 tools/serve.py`, and the file in the repository is `tools/server.py`. That is what a renamed script looks like to a stranger, and it is one of the ten failure classes in `docs/research/readme-failures.md`.

`run.sh` shows the whole loop:

1. Check the demo repository as it is. preflight exits 1 and names the step, the command, the error and the cause.
2. Copy it to a scratch directory, rename the one line in the README, and check again. preflight exits 0.

The demo repository is never modified. `expected-output.txt` is the output of a real run on 23 December 2026, kept so the demo can be compared without running it.
