"""Producer policy for SG13 only. Paths are fixed before the checks."""
from pathlib import Path
import hashlib
import json

SPEC = Path(".kiro/specs/trial")
PROOF = SPEC / "proof"
DECL = SPEC / "step.json"
PLAN = SPEC / "plan.json"
VERDICT = SPEC / "verdict.json"
LEDGER = Path(".kiro/steps/ledger.jsonl")
BRANCH = "step/trial"
REASON = "fixture exception"
FILES = ["result.json", "compare-base-edit.smt2", "compare-base-edit.txt",
         "census.smt2", "census.txt", "all-base.json", "all-edit.json"]


def paths():
    yield "criterion.log"
    yield "controls.log"
    yield "refused.json"
    for n in range(6):
        yield f"n{n}.json"
        for name in FILES:
            yield f"run{n}/{name}"
    for n in [2, 3, 4]:
        for suffix in ["inputs", "base", "edit"]:
            yield f"run{n}/witness-base-edit-{suffix}.json"
        for arm in ["base", "edit"]:
            yield f"regression-{n}-{arm}.json"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()


if __name__ == "__main__":
    print(encode(dict(branch=BRANCH, step="trial", override=REASON,
                      paths=sorted(str(PROOF / path) for path in paths()))).decode())
