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
            if name == "protect-before-reduce":
                assert archive.read(f"{name}/templates/tasks.md")
