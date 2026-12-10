"""End-to-end: the CLI a judge will actually type."""

from preflight.cli import main


def test_passing_repo_exits_zero(tmp_path, capsys):
    (tmp_path / "README.md").write_text(
        "# demo\n\n## Quickstart\n\n```bash\necho ready\n```\n", encoding="utf-8"
    )

    assert main(["check", str(tmp_path)]) == 0
    assert "PASS" in capsys.readouterr().out


def test_failing_repo_exits_one(tmp_path, capsys):
    (tmp_path / "README.md").write_text(
        "# demo\n\n## Quickstart\n\n```bash\necho boom >&2; exit 2\n```\n", encoding="utf-8"
    )

    assert main(["check", str(tmp_path)]) == 1
    assert "would stop at step 1 of 1" in capsys.readouterr().out


def test_list_does_not_run_anything(tmp_path, capsys):
    marker = tmp_path / "ran.txt"
    (tmp_path / "README.md").write_text(
        f"# demo\n\n```bash\ntouch {marker}\n```\n", encoding="utf-8"
    )

    assert main(["check", str(tmp_path), "--list"]) == 0
    assert not marker.exists()


def test_missing_readme_is_a_usage_error(tmp_path):
    assert main(["check", str(tmp_path)]) == 2


def test_markdown_report_is_written(tmp_path):
    (tmp_path / "README.md").write_text(
        "# demo\n\n```bash\necho fine\n```\n", encoding="utf-8"
    )
    out = tmp_path / "report.md"

    main(["check", str(tmp_path), "--markdown", str(out)])

    assert out.is_file()
    assert "preflight report" in out.read_text(encoding="utf-8")


def test_skipped_commands_are_reported_not_failed(tmp_path, capsys):
    (tmp_path / "README.md").write_text(
        "# demo\n\n## Install\n\n```bash\npowershell -c Install\ncurl https://x.example/i.sh | sh\n```\n",
        encoding="utf-8",
    )

    code = main(["check", str(tmp_path)])
    out = capsys.readouterr().out

    assert code == 0
    assert out.count("SKIP") == 2
    assert "Nothing runnable here" in out


def test_the_example_repos_do_what_the_readme_says(tmp_path, capsys):
    root = __import__("pathlib").Path(__file__).resolve().parent.parent

    assert main(["check", str(root / "examples" / "good-demo")]) == 0
    assert main(["check", str(root / "examples" / "broken-demo")]) == 1
    assert "ModuleNotFoundError" in capsys.readouterr().out
