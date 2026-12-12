"""Model setup uses only local fixtures. Never read or replace a real profile."""

import importlib.util
import os
from pathlib import Path
import subprocess
import sys

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/lesscode-setup.py"
spec = importlib.util.spec_from_file_location("setup_model", SCRIPT)
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)
SECRET = "fixture-secret"
PROFILE = ("LESSCODE_MODEL_API_STYLE=openai\nLESSCODE_MODEL_NAME=glm-5.3\n"
           "LESSCODE_MODEL_BASE_URL=https://api.z.ai/api/paas/v4\n"
           f"LESSCODE_MODEL_API_KEY={SECRET}\n")


@pytest.mark.parametrize("value", ["not-a-url", "http://example.org", "https://a:b@host",
                                   "https://host?key=value", "https://host:99999"])
def test_invalid_addresses(value):
    assert not setup.valid("BASE_URL", value)


def test_pasted_settings():
    assert setup.valid("BASE_URL", "http://127.0.0.1:8080/v1")
    assert setup.valid("BASE_URL", setup.ZAI)
    for value in ("YOUR_API_KEY", "Bearer value", "x\ny", "a#b", ""):
        assert not setup.valid("API_KEY", value)


def test_arrow_selection_and_thinking(monkeypatch):
    keys = iter(["down", "down", "up", "\r", "\r", "down", "\n", "7"])
    monkeypatch.setattr(setup, "menu_key", lambda: next(keys))
    names = [name for name, _, _ in setup.CHOICES]
    assert setup.CHOICES[setup.choose("API", names)] == (
        "Z.ai GLM-5.3", "openai", "https://api.z.ai/api/paas/v4")
    assert setup.reasoning("openai", "glm-5.3") == "max"
    assert setup.reasoning("openai", "glm-5.3") == "high"
    inputs = iter(["-42", "2048"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    assert setup.reasoning("anthropic", "example") == "2048"


@pytest.mark.parametrize("code", [0, 2, 3, 4, "timeout"])
def test_save_only_after_valid_response(tmp_path, monkeypatch, capsys, code):
    path = tmp_path / "model.env"
    path.write_text(PROFILE)
    pending = setup.with_reasoning(PROFILE, "max")
    assert setup.with_reasoning(pending, "") == PROFILE

    def check(cmd, **kwargs):
        assert cmd[1:3] == ["check", "--endpoint-env"]
        assert SECRET not in str(cmd)
        assert kwargs["stdin"] == subprocess.DEVNULL
        assert Path(cmd[3]).read_text() == pending
        assert path.read_text() == PROFILE
        if code == "timeout":
            raise subprocess.TimeoutExpired(cmd, 120)
        return subprocess.CompletedProcess(cmd, code)

    monkeypatch.setattr(subprocess, "run", check)
    assert setup.verify_and_save(path, Path("lesscode-model"), pending) == (code == 0)
    assert path.read_text() == (pending if code == 0 else PROFILE)
    if os.name != "nt" and code == 0:
        assert path.stat().st_mode & 0o777 == 0o600
    assert list(tmp_path.iterdir()) == [path]
    assert SECRET not in capsys.readouterr().out


def test_noninteractive_no_profile_then_existing_profile(tmp_path):
    env = {k: v for k, v in os.environ.items() if not k.startswith("LESSCODE_")}
    env.update(HOME=str(tmp_path), USERPROFILE=str(tmp_path), LESSCODE_MODEL_BIN=sys.executable)
    def run(*options):
        return subprocess.run([sys.executable, "-I", SCRIPT, *options], env=env,
                              capture_output=True, input="", text=True, timeout=5)
    result = run("--status")
    assert result.returncode == 2 and "regenerate run" in result.stdout
    assert run("--install").returncode == 0
    assert not list(tmp_path.iterdir())
    path = tmp_path / ".lesscode/model.env"
    path.parent.mkdir()
    path.write_text(setup.with_reasoning(PROFILE, "max"))
    result = run("--install")
    assert result.returncode == 0 and "glm-5.3" in result.stdout and "max" in result.stdout
    assert SECRET not in result.stdout + result.stderr
    path.write_text(setup.with_reasoning(PROFILE, "none"))
    result = run("--status")
    assert result.returncode == 2 and "REASONING_EFFORT" in result.stdout
    assert SECRET not in result.stdout + result.stderr
