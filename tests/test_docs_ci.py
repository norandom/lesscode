"""Regression tests for the documentation job and its native build decision."""

from pathlib import Path

import pytest

from tools import check_docs


@pytest.mark.parametrize("path", [
    "README.md", "AGENTS.md", "native/README.md", "docs/agents.md",
    "docs/images/example.png", "docs/research/dated/report.md", ".kiro/task_123_handover.md",
])
def test_documentation_only(path):
    assert check_docs.documentation(path)


@pytest.mark.parametrize("path", [
    "native/src/lib.rs", ".github/workflows/native-core.yml", ".dagger/main.go",
    ".agents/skills/deconvolute/SKILL.md", ".kiro/specs/change/step.json",
    "docs/experiments/annotation-driver/pack-guide-v3.md",
    "docs/examples/report-set/README.md", "docs/research/2026-12-15/sg56/domain.rs",
    "docs/research/2026-12-15/sg56/receipts.tar.xz", "docs/example.py", "unknown",
])
def test_native_inputs_and_unknown_files(path):
    assert not check_docs.documentation(path)


@pytest.mark.parametrize(("changes", "native"), [
    ({"README.md"}, "false"),
    ({"docs/install.md", "README.md", ".kiro/task_123_handover.md"}, "false"),
    ({"README.md", "native/src/main.rs"}, "true"),
    (set(), "true"),
])
def test_job_output(tmp_path, monkeypatch, changes, native):
    monkeypatch.chdir(tmp_path)
    output = tmp_path / "output"
    monkeypatch.setenv("GITHUB_OUTPUT", str(output))
    monkeypatch.setattr(check_docs, "changed_paths", lambda _: changes)
    monkeypatch.setattr(check_docs, "git_paths", lambda *_: set())
    assert check_docs.main("base") == 0
    assert output.read_text() == f"native={native}\n"


def test_manual_new_branch_and_unavailable_base_require_native():
    for base in ("", "0" * 40, "1" * 40):
        assert not check_docs.changed_paths(base)


def test_rename_checks_both_paths(monkeypatch):
    def diff(args):
        assert "--no-renames" in args and "-z" in args
        return b"native/old.rs\0docs/new\nname.md\0"

    monkeypatch.setattr(check_docs.subprocess, "check_output", diff)
    assert check_docs.changed_paths("before") == {"native/old.rs", "docs/new\nname.md"}


def test_readme_links_and_removed_targets(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    check_docs.anchors.cache_clear()
    Path("docs").mkdir()
    Path("docs/setup.md").write_text('## Install the CLI\n<a name="setup"></a>\n')
    Path("README.md").write_text(
        "[cli](docs/setup.md#install-the-cli) [alias](docs/setup.md#setup)\n"
        "[docs](https://github.com/norandom/lesscode/tree/main/docs)\n"
        "[dead](https://github.com/norandom/lesscode/blob/main/docs/setup.md#gone)\n"
        "![image](docs/removed.png)\n"
        "[external](https://example.org/)\n"
        "```md\n[example](missing.md)\n```\n"
    )
    files = {"README.md", "docs/setup.md"}
    assert check_docs.check_links(files, {"docs/removed.png"}) == 2
    messages = capsys.readouterr().out
    assert "missing target docs/removed.png" in messages
    assert "missing anchor" in messages and "#gone" in messages
