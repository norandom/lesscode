"""Only the guard, read-only transfer, tracer and evaluator enter this container."""
import hashlib
import json
import os
import re
import shutil
import subprocess as sp
import sys
from pathlib import Path

TRANSFER = Path("/transfer")
LEDGER = Path(".kiro/steps/ledger.jsonl")
VERDICT = Path(".kiro/specs/trial/verdict.json")
TRACE = Path("/tmp/exec.log")
ACCEPT = "step/trial: accepted"


def git(*args):
    return sp.check_output(["git", *args]).decode().strip()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else "absent"


def check(name, wanted, *, ref=None, policy="B", branch="step/trial", allowed=False):
    target = ref or name
    oid = git("rev-parse", "origin/" + target)
    git("checkout", "--quiet", "--detach", oid)
    assert git("status", "--porcelain") == ""
    if name == "G6":
        assert not VERDICT.exists()
        VERDICT.write_bytes(sp.check_output(["git", "show", f"origin/P:{VERDICT}"]))
    before = sha(LEDGER)
    fixture = TRANSFER / policy
    p = json.loads(fixture.read_bytes())
    env = dict(os.environ, SG13_POLICY=str(fixture))
    run = sp.run(["/trace/usr/bin/strace", "-f", "-qq", "-s", "512", "-e",
                  "trace=execve,execveat", "-o", str(TRACE), "/core", "step",
                  "guard", "--branch", branch, "--revision", oid],
                 env=env, text=True, capture_output=True, timeout=60)
    trace = TRACE.read_text()
    programs = re.findall(r'execve\("([^"]+)".* = 0$', trace, re.M)
    delta = git("diff", "--name-status", p["revision"], oid)
    print(json.dumps(dict(case=name, tip=oid, parents=git("show", "-s", "--format=%P", oid),
                          changes=delta.splitlines(), fixture=sha(fixture),
                          before=before, after=sha(LEDGER), code=run.returncode,
                          stdout=run.stdout.strip(), stderr=run.stderr.strip(),
                          trace=sha(TRACE), programs=sorted(set(programs)),
                          count=len(programs))), flush=True)
    assert programs and programs[0] == "/core" and len(programs) > 1, trace[:500]
    assert set(programs[1:]) == {"/usr/bin/git"} and "execveat(" not in trace
    assert sha(LEDGER) == before
    assert run.returncode == (0 if allowed else 1), run
    if allowed:
        assert run.stdout.strip() == wanted
    else:
        assert run.stdout.startswith("step/trial: refused: ") and wanted in run.stdout
    if name == "G6":
        VERDICT.unlink()


def main():
    clean = sys.argv[1] == "clean"
    assert not Path("/trial").exists() and not shutil.which("z3")
    git("clone", "--quiet", "--branch", "P", str(TRANSFER / (sys.argv[1] + ".bundle")), "/tmp/checkout")
    os.chdir("/tmp/checkout")
    assert not Path(".git/objects/info/alternates").exists()
    git("fsck", "--full", "--no-dangling")
    assert sha(Path("/core")) == json.loads(git("show", "origin/P:.kiro/specs/trial/proof/manifest.json"))["executables"]["core"]
    if clean:
        check("P", ACCEPT, allowed=True)
        return
    check("G1c", "missing .kiro/specs/trial/verdict.json")
    check("G1e", "wrong parents")
    check("G2", "changed input model/Cargo.toml")
    check("G3", "changed input .kiro/specs/trial/step.json")
    check("G4", "artifact mismatch")
    check("G5", "missing .kiro/specs/trial/proof/run2/compare-base-edit.smt2")
    check("G6", "missing .kiro/specs/trial/verdict.json")
    check("G7", "unregistered manifest", ref="foreign")
    check("G8", "untrusted plan", ref="P", policy="noplan")
    check("G9merge", "wrong parents")
    check("G9other", "wrong parents")
    check("G10dup", "ledger mismatch")
    check("G10link", "wrong mode")
    check("R1", "unregistered verdict")
    check("U", "other: not a step branch", ref="main", branch="other", allowed=True)
    check("O", "step/trial: overridden (fixture exception)", allowed=True)
    check("Ochanged", "changed input model/Cargo.toml")
    check("missing", "missing .kiro/specs/trial/proof/run2/result.json")
    check("refused", "artifact mismatch")
    check("removed", "unregistered verdict")
    check("disabled", "changed input .kiro/specs/trial/plan.json")
    check("receipt", "artifact mismatch")
    check("verdict", "unregistered verdict")


if __name__ == "__main__":
    main()
