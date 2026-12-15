"""Commit each adverse control on the disposable branch before trying the real gate."""
import json
from pathlib import Path
import shutil
import subprocess as sp

assert __debug__
root = Path("/trial")
repo = root / "reply"
out = root / "results"
decl = repo / ".kiro/specs/replies/step.json"
current = root / "current.json"


def git(*args):
    return sp.check_output(["git", *args], cwd=repo, text=True, timeout=30).strip()


def commit(path, message):
    git("add", str(path))
    git("commit", "-qm", message)
    return git("rev-parse", "HEAD")


def refuse(label, reason):
    work = root / "unexpected-check"
    with (out / (label + ".refusal")).open("wb") as stream:
        call = sp.run(["/trial/bind", "check", work], stdout=stream, stderr=sp.STDOUT, timeout=30)
    log = (out / (label + ".refusal")).read_text()
    assert call.returncode == 1 and reason in log, log
    assert not work.exists() and not (decl.parent / "verdict.json").exists()
    print(label, git("rev-parse", "HEAD"), log.strip(), flush=True)


def invalid_declarations(original):
    for name in ("omission", "substitution", "wrong-plan"):
        data = json.loads(original)
        if name == "omission":
            data["criteria"] = []
        elif name == "substitution":
            data["criteria"][0]["command"] = ["/bin/true"]
        else:
            data["criteria"][0]["command"][2] = "0" * 64
        decl.write_text(json.dumps(data))
        commit(decl, name)
        refuse(name, "committed declaration differs")
    decl.write_bytes(original)
    commit(decl, "restore selection")


def drift():
    shutil.copy(out / "regression.json", current)
    refuse("stale-selection", "stale plan")
    shutil.copy(out / "scheduled.json", current)
    lower = root / "lower.py"
    saved = lower.read_bytes()
    try:
        lower.write_bytes(saved + b"\n")
        refuse("model", "lower.py")
    finally:
        lower.write_bytes(saved)
    tests = repo / "tests/repair.rs"
    shutil.copy(root / "edits/regression.rs", tests)
    commit(tests, "reviewed regression")
    refuse("test-drift", "test selection stale")
    sp.run(["git", "switch", "-q", "--detach", "origin/regression"], cwd=root / "selection", check=True)
    shutil.copy(out / "regression.json", current)
    refuse("expired-command", "committed declaration differs")
    sp.run(["git", "switch", "-q", "main"], cwd=root / "selection", check=True)


if __name__ == "__main__":
    assert not (root / "step.json").exists()
    git("switch", "-qc", "step/replies")
    decl.parent.mkdir(parents=True)
    shutil.copy(out / "scheduled.json", current)
    original = sp.check_output(["/trial/bind", "issue"], timeout=30)
    (out / "generated.json").write_bytes(original)
    invalid_declarations(original)
    drift()
    git("branch", "-m", "adverse")
    git("switch", "-q", "main")
    shutil.copy(out / "scheduled.json", current)
    assert original == sp.check_output(["/trial/bind", "issue"], timeout=30)
    assert not list((root / "proofs").iterdir())
