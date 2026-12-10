"""The cause line is the difference between a useful report and a stack trace."""

from preflight.cause import explain


def test_missing_program():
    assert "not installed here" in explain("bash: uvicorn: command not found", 127)


def test_missing_module():
    assert "Python module" in explain("ModuleNotFoundError: No module named 'uvicorn'", 1)


def test_port_in_use():
    assert "port" in explain("OSError: [Errno 98] Address already in use", 1)


def test_missing_file():
    assert "not in the repo" in explain("python: can't open file 'app.py'", 2)


def test_credentials():
    assert "credentials" in explain("401 Unauthorized", 1)


def test_unknown_failure_is_honest_about_it():
    assert "whole story" in explain("Segmentation fault", 139)
