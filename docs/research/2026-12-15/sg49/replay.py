"""Run native checks through the generated declaration and link the actual attempts."""
import hashlib
import json
import shutil
import subprocess as sp
from datetime import datetime, timezone

from check import proofs, read, score, spec
from probe import commit, current, decl, git, out, repo, root

edits = root / "edits"
source = repo / "src/repair.rs"


def issue(name):
    generated = sp.check_output(["/trial/bind", "issue"], timeout=30)
    initial = (out / "generated.json").read_bytes()
    if name == "generated.json":
        assert generated == initial
    else:
        assert generated != initial
    decl.parent.mkdir(parents=True, exist_ok=True)
    decl.write_bytes(generated)
    shutil.copy(decl, out / name)
    commit(decl, "declare selected comparison")


def protect():
    source.write_bytes(sp.check_output(["git", "show", "main:src/repair.rs"], cwd=repo))
    commit(source, "restore original source")
    tests = repo / "tests/repair.rs"
    shutil.copy(edits / "regression.rs", tests)
    commit(tests, "pin unrecognized stop")
    sp.run(["git", "switch", "-q", "--detach", "origin/regression"],
           cwd=root / "selection", check=True, timeout=30)
    shutil.copy(out / "regression.json", current)
    issue("protected.json")


def capture(folder, before, expected):
    for name in ("verdict.json", "evidence.json"):
        path = repo / spec / name
        if path.exists():
            shutil.move(path, folder / name)
    created = set(proofs.iterdir()) - before
    if not created:
        assert not (folder / "evidence.json").exists()
        return False
    result, = created
    for path in result.iterdir():
        if path.suffix in (".json", ".smt2", ".out"):
            shutil.copy(path, folder)
    item, = read(folder / "evidence.json")["criteria"]
    selected, = read(decl)["criteria"]
    assert item == dict(selected, exit_code=int(bool(expected)), passed=not expected)
    return True


def attempt(case, original, expected, parent):
    folder = out / case
    folder.mkdir()
    shutil.copy(edits / (original + ".rs"), source)
    revision = commit(source, case)
    prior, src, tests = (edits / (original + ".ids")).read_text().splitlines()
    assert [src, tests] == [git("rev-parse", "HEAD:" + p) for p in ("src", "tests")]
    assert not git("status", "--porcelain")
    selection = hashlib.sha256(current.read_bytes()).hexdigest()
    assert read(decl)["criteria"][0]["command"][2] == selection
    link = dict(base=git("rev-parse", "main"), revision=revision, original=prior,
                previous=parent, plan=selection, source=src, tests=tests)
    (folder / "attempt.json").write_text(json.dumps(link, indent=2) + "\n")
    print(datetime.now(timezone.utc), case, revision, selection, flush=True)
    before = set(proofs.iterdir())
    cmd = ["/trial/bind", "check", root / ("check-" + case)]
    with (folder / "check.log").open("wb") as stream:
        status = sp.run(cmd, stdout=stream, stderr=sp.STDOUT, timeout=900).returncode
    created = capture(folder, before, expected)
    score(case, revision, expected, status, created)
    return revision


if __name__ == "__main__":
    git("switch", "-qc", "step/replies", "main")
    issue("generated.json")
    first = attempt("missed", "db09747", "evidence for criteria", None)
    protect()
    second = attempt("pinned", "f043691", "tests and fault runs", first)
    attempt("repair", "0b4af29", None, second)
