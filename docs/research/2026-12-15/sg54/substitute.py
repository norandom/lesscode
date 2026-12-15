"""Challenge the input and executable checks before the first observation."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

assert __debug__
trial = Path("/trial")
attempt = sys.argv[1]
os.environ["SG51"] = attempt
proof = trial / "proofs" / attempt
active = trial / "live/active.json"
state = active.read_bytes()
base = proof / "base.exe"
step = proof / "step.exe"
log = trial / "out" / f"build-{attempt}.log"


def run(*command):
    return subprocess.run(command, input=b"[6,0]\n", capture_output=True, timeout=30)


def refused(args, reason):
    proc = run(trial / "bind", *args)
    assert proc.returncode == 1 and not proc.stdout and proc.stderr == f'Error: "{reason}"\n'.encode(), proc


def withheld():
    assert active.read_bytes() == state
    assert not (trial / "out/contract.json").exists()
    assert not (proof / "observed.json").exists()
    assert not (trial / "live" / attempt / "1.smt2").exists()
    for action in ("record", "guard"):
        args = [trial / "verify", action, active, trial / "current.json", "2026-12-15"]
        if action == "guard":
            args.append("HEAD")
        result = run(*args)
        assert result.returncode == 1 and result.stdout.startswith(b"refused No such file")
    assert not (trial / "reply/.kiro/steps/ledger.jsonl").exists()


def challenge(label, changes, reason, worker=False):
    saved = {path: path.read_bytes() for path in changes}
    assert changes != saved
    try:
        for path, data in changes.items():
            path.write_bytes(data)
        if worker:
            refused(["sources"], reason)
        else:
            refused(["observe", "base"], reason)
            refused(["observe", "step"], reason)
            refused(["solve", "-T:10", proof / "query.smt2"], reason)
        withheld()
        with log.open("a") as stream:
            print(label, reason, "withheld", file=stream)
    finally:
        for path, data in saved.items():
            path.write_bytes(data)


def probe():
    for name in ("src/repair.rs", "src/main.rs", "Cargo.toml", "Cargo.lock"):
        path = Path(name)
        challenge("worker", {path: path.read_bytes() + b"\n"}, "worker " + name, True)
    driver = proof / "base/src/main.rs"
    challenge("driver", {driver: driver.read_bytes() + b"\n"}, "built source base src/main.rs")
    lock = proof / "step/Cargo.lock"
    challenge("lock", {lock: lock.read_bytes() + b"\n"}, "built source step Cargo.lock")
    record = proof / "build.json"
    challenge("record", {record: b"{}"}, "build record")
    challenge("exchange", {base: step.read_bytes(), step: base.read_bytes()}, "binary base")
    challenge("base-twice", {step: base.read_bytes()}, "binary step")
    if attempt == "1":
        clean = (trial / "clean.exe").read_bytes()
        assert hashlib.sha256(clean).hexdigest() == "a4cabd5a7f264867f6a7882c227d5ec124336eb86ab536f39de143b99bab05e2"
        challenge("repair-on-fault", {step: clean}, "binary step")
    assert json.loads(state)["build"] == hashlib.sha256(record.read_bytes()).hexdigest()


probe()
