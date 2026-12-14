"""Collect fresh check outputs. Never select a submitted manifest."""
from datetime import datetime, timezone
import json
import shutil
import subprocess as sp
import sys
from bind import (begin, check_inputs, current, encode, git, out, require, root,
                  seal, spec)

repo = root / "reply"


def launch(name, dest):
    proofs = root / "proofs"
    before = set(proofs.iterdir())
    for filename in ("verdict.json", "evidence.json"):
        (repo / spec / filename).unlink(missing_ok=True)
    args = ["core", "step", "check", "--repo", repo, "--declaration",
            spec + "step.json", "--work", root / ("check-" + name)]
    with (dest / "check.log").open("wb") as stream:
        result = sp.run(args, cwd=repo, stdout=stream, stderr=sp.STDOUT, timeout=900)
    for path in (repo / spec).glob("*.json"):
        shutil.copy(path, dest)
    return result.returncode, set(proofs.iterdir()) - before


def replay(proof):
    words = json.loads((proof / "inputs.json").read_bytes())
    data = b"".join(encode(w) for w in words)
    return sp.check_output([proof / "base.exe"], input=data, timeout=15)


def collect(dest, created):
    proof, = created
    raw = {p.name: p.read_bytes() for p in proof.iterdir()
           if p.suffix in (".smt2", ".out", ".json")}
    raw["evidence.json"] = (dest / "evidence.json").read_bytes()
    native = (dest / "verdict.json").read_bytes()
    return raw, native, proof, replay(proof)


def run(name):
    dest = out / name
    dest.mkdir()
    state = begin(repo)
    (dest / "start.json").write_bytes(current.read_bytes())
    print(name, datetime.now(timezone.utc), state["attempt"], flush=True)
    status, created = launch(name, dest)
    check_inputs(repo, "HEAD")
    (dest / "status").write_text(str(status))
    if status == 0:
        files = seal(state, *collect(dest, created))
        (dest / "bundle").mkdir()
        for filename, data in files.items():
            (dest / "bundle" / filename).write_bytes(data)
    else:
        require(status == 1 and not created, "unexpected failed check")
        require(current.read_bytes() == encode(state), "retry retained a digest")
    (dest / "end.json").write_bytes(current.read_bytes())
    print(name, datetime.now(timezone.utc), status, flush=True)
    return status


if __name__ == "__main__":
    if sys.argv[1] == "pair":
        require(run("first") == run("selected") == 0, "clean check")
    else:
        solver = root / "solver/usr/bin/z3"
        withheld = solver.with_suffix(".withheld")
        solver.rename(withheld)
        try:
            require(run("retry") == 1, "retry accepted")
        finally:
            withheld.rename(solver)
