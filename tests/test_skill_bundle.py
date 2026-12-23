"""The skill folder carries a copy of the checker; these tests keep it honest."""

import importlib.util
import shutil
from pathlib import Path

from preflight.cli import main

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "preflight"


def _build_skill():
    spec = importlib.util.spec_from_file_location("build_skill", ROOT / "scripts" / "build_skill.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_bundle_matches_the_package():
    assert _build_skill().drift() == []


def test_skill_folder_has_what_an_install_needs():
    for name in ("SKILL.md", "README.md", "scripts/check.py", "demo/run.sh"):
        assert (SKILL / name).is_file(), name


def test_frontmatter_names_the_skill_and_says_when_to_use_it():
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    assert text.startswith("---\n")
    header = text.split("---", 2)[1]
    assert "name: preflight" in header
    assert "description: " in header


def test_demo_catches_the_break_and_the_fix_clears_it(tmp_path, capsys):
    demo = SKILL / "demo" / "stranger-demo"

    assert main(["check", str(demo)]) == 1
    assert "would stop at step 1 of 1" in capsys.readouterr().out

    fixed = tmp_path / "repo"
    shutil.copytree(demo, fixed)
    readme = fixed / "README.md"
    readme.write_text(
        readme.read_text(encoding="utf-8").replace("tools/serve.py", "tools/server.py"),
        encoding="utf-8",
    )
    assert main(["check", str(fixed)]) == 0
    assert "PASS" in capsys.readouterr().out
