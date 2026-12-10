"""The default has to be the quickstart, not every example in the README."""

from preflight.readme_parse import Command
from preflight.select import select


def cmd(text, section, block=0):
    return Command(text=text, section=section, line_no=1, block=block)


README = [
    cmd("pip install bat", "Installation"),
    cmd("brew install bat", "Installation"),
    cmd("bat README.md", "How to use"),
    cmd("bat src/*.rs", "How to use"),
    cmd("bat --theme=TwoDark file.rs", "How to use"),
]


def test_prefers_quickstart_sections():
    selection = select(README)

    assert [c.text for c in selection.commands] == ["pip install bat", "brew install bat"]
    assert "quickstart" in selection.reason


def test_falls_back_to_the_first_block():
    commands = [cmd("python app.py", "A demo", block=0), cmd("python other.py", "Later", block=1)]

    selection = select(commands)

    assert [c.text for c in selection.commands] == ["python app.py"]
    assert "first block" in selection.reason


def test_run_all_keeps_everything():
    selection = select(README, run_all=True)

    assert len(selection.commands) == 5


def test_limit_truncates_and_reports_the_omission():
    selection = select(README, run_all=True, limit=2)

    assert len(selection.commands) == 2
    assert selection.omitted == 3


def test_no_commands_is_an_empty_selection():
    assert select([]).commands == []
