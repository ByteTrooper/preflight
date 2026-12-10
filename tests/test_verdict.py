"""The report is the product; the wording is part of the interface."""

from preflight.runner import StepResult
from preflight.verdict import Report


def step(command, exit_code=0, stderr="", stdout="", duration=0.5, timed_out=False, section="Run"):
    return StepResult(
        command=command,
        section=section,
        exit_code=exit_code,
        duration_s=duration,
        stdout=stdout,
        stderr=stderr,
        timed_out=timed_out,
    )


def test_all_green_is_a_pass():
    report = Report(target="/repo", workdir="/tmp/x", steps=[step("a"), step("b")])

    assert report.status == "pass"
    assert "README works" in report.summary()


def test_failure_names_the_step_and_the_error():
    report = Report(
        target="/repo",
        workdir="/tmp/x",
        steps=[step("make"), step("make run", exit_code=127, stderr="make: not found")],
    )

    summary = report.summary()

    assert report.status == "fail"
    assert "step 2 of 2" in summary
    assert "make: not found" in summary


def test_timeout_reads_as_a_timeout():
    report = Report(target="/repo", workdir="/tmp/x", steps=[step("serve", timed_out=True, exit_code=124)])

    assert "timed out" in report.summary()


def test_empty_readme_is_not_a_failure_claim():
    report = Report(target="/repo", workdir="/tmp/x", steps=[])

    assert report.status == "empty"
    assert "Nothing to check" in report.summary()


def test_json_shape_is_stable():
    report = Report(target="/repo", workdir="/tmp/x", steps=[step("a", duration=1.234)])

    payload = report.to_dict()

    assert payload["status"] == "pass"
    assert payload["steps"][0]["command"] == "a"
    assert payload["steps"][0]["duration_s"] == 1.234


def test_markdown_contains_a_table_and_the_error():
    report = Report(target="/repo", workdir="/tmp/x", steps=[step("uvicorn app:main", exit_code=1, stderr="No module named uvicorn")])

    markdown = report.to_markdown()

    assert "| # | Command |" in markdown
    assert "No module named uvicorn" in markdown
