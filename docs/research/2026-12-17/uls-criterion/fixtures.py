import json
import os
from pathlib import Path
import shutil
import subprocess

root = Path("/trial")
prev = root / "prev/logs"
logs = root / "records"
arms = "original equivalent fault protected repair".split()
decl = Path(".kiro/specs/trial/step.json")
site = Path("src/itsdangerous/serializer.py")
command = ["python3", "-I", "-B", "tests/cursor.py"]
os.environ.update(GIT_AUTHOR_DATE="2026-12-17T14:49:00Z", GIT_COMMITTER_DATE="2026-12-17T14:49:00Z",
                  HOME="/trial", LC_ALL="C.UTF-8")


def git(path, *args):
    return subprocess.check_output(["git", "-c", "user.name=Study", "-c", "user.email=study@localhost",
                                    *args], cwd=path, text=True, timeout=10).strip()


def commit(tree, label):
    git(tree, "add", ".")
    git(tree, "commit", "-qm", label)
    return git(tree, "rev-parse", "HEAD")


def prepare(arm):
    source = root / arm
    assert git(source, "rev-parse", "HEAD") == json.loads((prev / "heads.json").read_bytes())[arm]
    tree = root / "cases" / arm
    tree.mkdir(parents=True)
    git(tree, "init", "-qb", "main")
    git(tree, "fetch", "-q", str(prev / (arm + ".bundle")), "main")
    config = json.loads((source / decl).read_bytes())
    git(tree, "switch", "-qc", "main", config["base"])
    assert git(tree, "rev-parse", "HEAD^{tree}") == git(root / "original", "rev-parse", "HEAD~1^{tree}")
    config["criteria"] = [dict(id="stream-position", command=command)]
    (tree / decl.parent).mkdir(parents=True)
    (tree / decl).write_text(json.dumps(config, indent=2))
    shutil.copyfile("/kit/observe.py", tree / "tests/read_stream.py")
    shutil.copyfile("/kit/cursor.py", tree / "tests/cursor.py")
    shutil.copyfile(prev / "original-plain.out", tree / "tests/reference.txt")
    commit(tree, "Freeze stream criterion")
    if arm in ("protected", "repair"):
        shutil.copyfile(source / "tests/test_cursor.py", tree / "tests/test_cursor.py")
        commit(tree, "Add regression on unchanged source")
    if arm != "original":
        shutil.copyfile(root / ("fault" if arm == "repair" else arm) / site, tree / site)
        commit(tree, "Extra newline" if arm == "equivalent" else "Lose cursor movement")
    if arm == "repair":
        shutil.copyfile(source / site, tree / site)
        commit(tree, "Restore original read")
    for f in config["scope"] + ["pyproject.toml", "tests/test_itsdangerous/test_serializer.py"]:
        assert (tree / f).read_bytes() == (source / f).read_bytes()
    assert not git(tree, "status", "--porcelain")
    print(arm, git(tree, "rev-parse", "HEAD"), git(tree, "rev-parse", "HEAD^{tree}"))


if __name__ == "__main__":
    for key in arms:
        prepare(key)
