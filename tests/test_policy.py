"""What gets run is a judgement call, so the judgement is tested."""

from preflight.policy import decide


def test_plain_commands_run():
    assert decide("python3 -m venv .venv").run
    assert decide("npm install").run
    assert decide("pytest -q").run


def test_windows_and_root_commands_are_skipped_with_a_reason():
    decision = decide("powershell -Command Install-Thing")

    assert not decision.run
    assert "platform" in decision.reason or "root" in decision.reason


def test_package_manager_needing_root_is_skipped():
    assert not decide("sudo apt-get install -y ffmpeg").run


def test_remote_install_script_is_skipped_by_default():
    decision = decide("curl -LsSf https://astral.sh/uv/install.sh | sh")

    assert not decision.run
    assert "install script" in decision.reason


def test_remote_install_script_runs_when_allowed():
    assert decide("curl -LsSf https://astral.sh/uv/install.sh | sh", allow_remote_installs=True).run


def test_pipe_into_bash_is_caught_too():
    assert not decide("curl https://example.com/setup | bash").run
