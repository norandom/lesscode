"""Exercise the same installer from a checkout or an extracted release."""

import re
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/install-skills.py"
NAMES = {"lesscode-discovery", "deconvolute", "untangle-state",
         "protect-before-reduce", "refactor-in-steps"}


def run(project, *agents):
    return subprocess.run([sys.executable, SCRIPT, project, *agents],
                          text=True, capture_output=True)


@pytest.mark.parametrize("agent,folder", [
    ("codex", ".agents"), ("vibe", ".agents"), ("antigravity", ".agents"),
    ("opencode", ".agents"), ("claude-code", ".claude"), ("zcode", ".zcode"),
])
def test_project(tmp_path, agent, folder):
    project = tmp_path / "my project"
    project.mkdir()
    for _ in range(2):
        result = run(project, agent)
        assert result.returncode == 0, result.stderr
    root = project / folder / "skills"
    assert {p.parent.name for p in root.glob("*/SKILL.md")} == NAMES
    for doc in root.rglob("*.md"):
        for link in re.findall(r'\]\(([^)]+)\)', doc.read_text(encoding="utf-8")):
            if not link.startswith("https://"):
                assert (doc.parent / link).is_file(), link


def test_conflict_before_any_copy(tmp_path):
    existing = tmp_path / ".zcode/skills/deconvolute/SKILL.md"
    existing.parent.mkdir(parents=True)
    existing.write_text("custom")
    assert run(tmp_path, "vibe", "zcode").returncode != 0
    assert existing.read_text() == "custom"
    assert not (tmp_path / ".agents").exists()


def test_shared_directory_and_uploads(tmp_path):
    result = run(tmp_path, "codex", "opencode", "vibe", "claude-desktop")
    assert result.returncode == 0, result.stderr
    uploads = tmp_path / "lesscode-uploads"
    assert {p.stem for p in uploads.glob("*.zip")} == NAMES
    for name in NAMES:
        with ZipFile(uploads / (name + ".zip")) as archive:
            assert archive.read(f"{name}/SKILL.md").startswith(b"---")
            assert b"](../" not in archive.read(f"{name}/SKILL.md")
            assert all(p.startswith(name + "/") for p in archive.namelist())
            if name == "lesscode-discovery":
                assert archive.read(f"{name}/references/experiment-record.md")
                assert archive.read(f"{name}/references/brownfield.md")
            if name == "protect-before-reduce":
                assert archive.read(f"{name}/templates/tasks.md")


def personal(home, *clients):
    import os
    env = dict(os.environ, HOME=str(home), USERPROFILE=str(home))
    return subprocess.run([sys.executable, "-I", SCRIPT, "--global", *clients],
                          env=env, text=True, capture_output=True)


def test_global_detects_profiles_and_preserves_local_changes(tmp_path):
    profiles = [".claude", ".zcode", ".gemini/config"]
    for profile in profiles:
        (tmp_path / profile).mkdir(parents=True)
    for _ in range(2):
        result = personal(tmp_path)
        assert result.returncode == 0, result.stderr
    for profile in profiles + [".agents"]:
        root = tmp_path / profile / "skills"
        assert {p.parent.name for p in root.glob("*/SKILL.md")} == NAMES
        assert (root / "protect-before-reduce/templates/tasks.md").is_file()
    local = tmp_path / ".zcode/skills/deconvolute/SKILL.md"
    local.write_text("custom")
    assert personal(tmp_path).returncode != 0
    assert local.read_text() == "custom"


def test_global_limits_destinations(tmp_path):
    assert personal(tmp_path, "claude-desktop").returncode != 0
    assert personal(tmp_path, "unknown").returncode != 0
    assert personal(tmp_path, "vibe", "opencode", "codex").returncode == 0
    assert list(tmp_path.iterdir()) == [tmp_path / ".agents"]
    assert personal(tmp_path, "antigravity").returncode == 0
    assert (tmp_path / ".gemini/config/skills/deconvolute/SKILL.md").is_file()
