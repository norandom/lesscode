"""Supply the independent R282 captures to the verifier, before reading submissions."""
import hashlib
import json
import subprocess
from pathlib import Path

root = Path("/trial")
repo = root / "repo"
archive = root / "results"
out = root / "out"
directory = ".kiro/specs/replies"
ledger = ".kiro/steps/ledger.jsonl"
declaration = directory + "/step.json"
clean = "c310f2c14224aa804f720965418d464132bc124e"
plan = archive / "regression.json"
contract = out / "contract.json"
current = root / "current.json"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=repo, timeout=30).decode().strip()


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def check_execution(folder, attempt, verdict, criterion, passed):
    evidence = read(folder / "evidence.json")
    receipt = read(folder / "receipt.json")
    for item in (evidence, receipt):
        assert item["base"] == attempt["base"]
        assert item["revision"] == attempt["revision"]
    assert evidence["hashes"] == verdict["hashes"]
    assert evidence["criteria"] == [dict(criterion, passed=passed, exit_code=int(not passed))]
    assert receipt["passed"] is passed and receipt["cases"] == 399
    assert receipt["differences"] == (0 if passed else 77)
    assert receipt["solver"] == ("unsat" if passed else "sat")
    assert (folder / "solver.out").read_text().splitlines()[0] == receipt["solver"]
    assert (folder / "query.smt2").stat().st_size > 0


def check_attempt(name, original, previous, binary):
    folder = archive / name
    attempt = read(folder / "attempt.json")
    rev = attempt["revision"]
    ids = (archive / "edits" / (original + ".ids")).read_text().splitlines()
    assert ids == [attempt[k] for k in ("original", "source", "tests")]
    assert ids[1:] == [git("rev-parse", rev + ":" + key) for key in ("src", "tests")]
    assert attempt["base"] == git("rev-parse", "main") == git("rev-parse", "5447a31")
    assert attempt["previous"] == previous
    git("merge-base", "--is-ancestor", previous or attempt["base"], rev)
    selected = archive / "scheduled.json" if name == "missed" else plan
    assert attempt["plan"] == digest(selected)
    assert read(selected)["inputs"]["tests"] == attempt["tests"]
    assert read(selected)["inputs"]["src"] == git("rev-parse", "main:src")
    decl = archive / ("generated.json" if name == "missed" else "protected.json")
    assert git("rev-parse", rev + ":" + declaration) == git("hash-object", str(decl))
    criterion, = read(decl)["criteria"]
    assert criterion["command"] == ["/trial/bind", "execute", digest(selected),
                                     digest(archive / "adapter.sha256"), binary]
    verdict = read(folder / "verdict.json")
    assert verdict["base"] == attempt["base"] and verdict["revision"] == rev
    assert verdict["result"] == ("accepted" if name == "repair" else "refused")
    if name == "pinned":
        assert not any((folder / f).exists() for f in ("evidence.json", "query.smt2", "solver.out"))
    else:
        check_execution(folder, attempt, verdict, criterion, name == "repair")
    print(name, rev, attempt["plan"], verdict["result"])
    return rev


def prepare():
    assert __debug__
    binary, = [line.split()[0] for line in (archive / "runtime.sha256").read_text().splitlines()
               if line.endswith("  bind")]
    first = check_attempt("missed", "db09747", None, binary)
    pinned = check_attempt("pinned", "f043691", first, binary)
    revision = check_attempt("repair", "0b4af29", pinned, binary)
    names = ["attempt.json", "evidence.json", "query.smt2", "solver.out", "receipt.json", "verdict.json"]
    files = {f: digest(archive / "repair" / f) for f in names}
    files["selected.json"] = digest(plan)
    pins = dict(base=git("rev-parse", "main"), revision=revision, plan=digest(plan),
                declaration=digest(archive / "protected.json"), verdict=files["verdict.json"],
                clean=clean, files=files)
    write(contract, dict(pins=pins, base=pins["base"], candidate=revision, declaration=declaration,
                         directory=directory, ledger=ledger, files=sorted(files), format="Native"))
    write(current, pins)
    return pins
