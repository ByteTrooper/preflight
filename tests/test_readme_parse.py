"""The parser decides what gets run, so it gets the hostile cases."""

from preflight.readme_parse import parse_readme

README = """# demo project

Intro text with `inline code` that is not a command.

## Install

```bash
python3 -m venv .venv
. .venv/bin/activate
# this comment is not a command
```

## Run

```console
$ uvicorn app:main --port 8000
INFO:     Uvicorn running on http://127.0.0.1:8000
```

```json
{"not": "a shell block"}
```

### With a continuation

```sh
docker run -it \\
  --rm demo:latest
```
"""


def test_finds_commands_in_order(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text(README, encoding="utf-8")

    parsed = parse_readme(readme)
    texts = [c.text for c in parsed.commands]

    assert texts == [
        "python3 -m venv .venv",
        ". .venv/bin/activate",
        "uvicorn app:main --port 8000",
        "docker run -it \\\n--rm demo:latest",
    ]


def test_tags_each_command_with_its_section(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text(README, encoding="utf-8")

    parsed = parse_readme(readme)
    sections = {c.text: c.section for c in parsed.commands}

    assert sections["python3 -m venv .venv"] == "Install"
    assert sections["uvicorn app:main --port 8000"] == "Run"
    assert sections["docker run -it \\\n--rm demo:latest"] == "With a continuation"


def test_console_blocks_drop_output_lines(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text(README, encoding="utf-8")

    parsed = parse_readme(readme)
    assert not any("Uvicorn running" in c.text for c in parsed.commands)


def test_non_shell_fences_are_ignored(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text(README, encoding="utf-8")

    parsed = parse_readme(readme)
    assert not any("not" in c.text and "shell" in c.text for c in parsed.commands)


def test_section_filter_is_case_insensitive(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text(README, encoding="utf-8")

    parsed = parse_readme(readme)
    assert [c.text for c in parsed.in_sections(["run"])] == ["uvicorn app:main --port 8000"]


def test_readme_without_commands_is_empty(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text("# nothing here\n\nJust prose.\n", encoding="utf-8")

    assert parse_readme(readme).commands == []
