"""The runner is process control: it gets tested for the ways processes misbehave."""

from preflight.readme_parse import Command
from preflight.runner import copy_repo, run_command, run_steps


def test_successful_command(tmp_path):
    result = run_command("echo hello", cwd=tmp_path)

    assert result.ok
    assert result.exit_code == 0
    assert "hello" in result.stdout


def test_failure_is_reported_not_raised(tmp_path):
    result = run_command("echo boom >&2; exit 3", cwd=tmp_path)

    assert not result.ok
    assert result.exit_code == 3
    assert result.first_error_line() == "boom"


def test_silent_failure_still_says_something(tmp_path):
    result = run_command("exit 7", cwd=tmp_path)

    assert not result.ok
    assert "7" in result.first_error_line()


def test_timeout_is_marked(tmp_path):
    result = run_command("sleep 5", cwd=tmp_path, timeout=0.3)

    assert result.timed_out
    assert not result.ok
    assert result.exit_code == 124


def test_commands_run_in_the_given_directory(tmp_path):
    (tmp_path / "marker.txt").write_text("here", encoding="utf-8")
    result = run_command("cat marker.txt", cwd=tmp_path)

    assert result.ok
    assert "here" in result.stdout


def test_copy_skips_vcs_and_venvs(tmp_path):
    source = tmp_path / "repo"
    (source / ".git").mkdir(parents=True)
    (source / ".venv" / "bin").mkdir(parents=True)
    (source / "app.py").write_text("print('hi')", encoding="utf-8")
    (source / ".git" / "config").write_text("x", encoding="utf-8")

    copy = copy_repo(source, tmp_path / "copy")

    assert (copy / "app.py").is_file()
    assert not (copy / ".git").exists()
    assert not (copy / ".venv").exists()


def test_run_steps_stops_at_first_failure(tmp_path):
    commands = [
        Command(text="true", section="A", line_no=1, block=0),
        Command(text="false", section="A", line_no=2, block=0),
        Command(text="echo never", section="A", line_no=3, block=0),
    ]

    results = run_steps(commands, cwd=tmp_path)

    assert len(results) == 2
    assert results[-1].exit_code == 1


def test_keep_going_runs_everything(tmp_path):
    commands = [
        Command(text="false", section="A", line_no=1, block=0),
        Command(text="echo after", section="A", line_no=2, block=0),
    ]

    results = run_steps(commands, cwd=tmp_path, keep_going=True)

    assert len(results) == 2
    assert "after" in results[1].stdout


def test_traceback_reports_the_last_line_not_the_word_traceback(tmp_path):
    result = run_command("python3 -c 'import missing_module_xyz'", cwd=tmp_path)

    assert not result.ok
    assert result.first_error_line().startswith("ModuleNotFoundError")
