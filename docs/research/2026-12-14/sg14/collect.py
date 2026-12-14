"""Retain the SG14 records from a completed /trial directory."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tarfile


def git(*args):
    return subprocess.check_output(["git", "-C", "src", *args])


def load(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


files = [Path(name) for name in ("batch.log","regressions.log","schedule-tests.log","original-tip","first-batch/batch.log",
    "first-batch/private/write-verdict.json","first-batch/private/write.log",
    "first-batch/private/base-run.json","first-batch/private/step-run.json")]
inputs = [Path(name) for name in (
    "src/model/Cargo.lock","src/native/Cargo.lock","engine/native/Cargo.lock",
    "engine/native/src/step/smt.rs","engine/native/src/step/check.rs","lower/src/main.rs","lower/src/lib.rs",
    "lower/src/stop.rs","reference.rs","reference-repair.rs","observer/model/examples/sg6.rs",
    "bin/core","target/debug/sg6-lower","z3/usr/bin/z3","bin/cargo-nextest")]
Path("inputs.sha256").write_text("".join(f"{sha(p)}  {p}\n" for p in inputs))
files = [p for p in files if p.is_file()]
files.append(Path("inputs.sha256"))
for layout in ("original","renamed","private"):
    out = Path("results", layout)
    base = (out / "base").read_text().strip()
    tip = (out / "tip").read_text().strip()
    plan = load(out / "plan.json")
    for path, oid in plan["smt"]["scope"].items():
        assert git("rev-parse", f"{base}:{path}").decode().strip() == oid
    (out / "declaration.json").write_bytes(git("show",f"{tip}:.kiro/specs/trial/step.json"))
    (out / "source.diff").write_bytes(git("diff",Path("original-tip").read_text().strip(),tip,"--","model"))
    if layout == "private":
        bad = (out / "bad-tip").read_text().strip()
        assert git("show", f"{bad}:.kiro/specs/trial/plan.json") == (out / "plan.json").read_bytes()
        (out / "write.diff").write_bytes(git("diff",tip,bad,"--","model"))
    proof = Path("proofs",tip)
    files.extend([*out.iterdir(), *proof.glob("n*.json"), proof / "criterion.log"])
    for run in sorted(proof.glob("run*")):
        files.extend(p for p in run.iterdir() if p.is_file())
with tarfile.open(sys.argv[1],"w:xz") as archive:
    for path in sorted(files):
        archive.add(path)
