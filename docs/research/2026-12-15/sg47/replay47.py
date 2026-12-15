"""Independent controls and dispatch to the unchanged SG46 scorer."""
import hashlib
import subprocess as sp
import sys
import check

out = check.results


def audit():
    plan = check.read(out / "scheduled.json")
    config = check.read(out / "config.json")
    assert plan["base"] == check.git("rev-parse", "main")
    assert plan["smt"] == "required" and plan["issues"] == []
    assert plan["ordinary"] == config["test"]
    assert sorted(plan["scope"]["files"]) == sorted(config["files"] + ["tests/repair.rs"])
    assert set(plan["observations"]) == {"requests", "judgments", "attempts", "termination", "payload"}
    assert all(plan["observations"].values())
    assert plan["domain"]["cases"] == 399 and len(plan["scope"]["edges"]) == 6
    for name in ("manifest", "lock", "tests", "effect", "omitted"):
        fresh = check.read(out / (name + ".json"))
        assert fresh["smt"] == "withheld" and fresh["issues"] and fresh["adapter"] is None
        assert fresh["ordinary"] == plan["ordinary"]
    assert "unqualified input src" in check.read(out / "effect.json")["issues"]
    assert check.read(out / "regression.json")["smt"] == "required"
    print("All planning controls passed.", flush=True)


def dispatch(case, revision, expected, selection):
    profile = out / "reply.json"
    receipt = out / (selection + ".json")
    plan = check.read(receipt)
    declaration = check.trial / "step.json"
    assert hashlib.sha256(declaration.read_bytes()).hexdigest() == (
        "810c8bae7d15a1888bada29c602e5ce8a9e0f483391f67dd88e3b999cd6ff7f5")
    criterion, = check.read(declaration)["criteria"]
    assert plan["adapter"] == criterion["id"] and plan["smt"] == "required"
    assert plan["ordinary"] == check.read(declaration)["test"]
    for path in ("tests", "Cargo.toml", "Cargo.lock"):
        assert check.git("rev-parse", revision + ":" + path) == plan["inputs"][path]
    with (out / (case + ".plan")).open("wb") as stream:
        sp.run(["schedule", profile, "/trial/solver/usr/bin/z3", receipt],
               cwd=check.trial / selection, timeout=30, check=True, stdout=stream)
    print(case, hashlib.sha256(receipt.read_bytes()).hexdigest(), flush=True)
    check.check(case, revision, expected)


if __name__ == "__main__":
    audit()
    if sys.argv[1] == "replay":
        check.preflight()
        dispatch("missed", "db09747ce1ef307c416f52e1978ca5d090648aa3", "evidence for criteria", "scheduled")
        dispatch("pinned", "f0436917f882a4259b22700e945b78c8e30465ee", "tests and fault runs", "regression")
        dispatch("repair", "0b4af29588fecbe69fb5014fe2e8c9ffc814a653", None, "regression")
