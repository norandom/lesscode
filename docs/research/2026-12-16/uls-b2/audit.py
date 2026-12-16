"""Cross-check native answers against ordinary Python values in the frozen messages."""
import hashlib
import json
from pathlib import Path
import sys

if not __debug__:
    sys.exit("assertions required")
raw = Path("requests.jsonl").read_bytes()
assert hashlib.sha256(raw).hexdigest() == "f6a4f4248fcb92938d54a9c2eb49e7d05ab4c547a15cddfa9db159ab30cb122d"
queries = [json.loads(row) for row in raw.splitlines()]
answers = [json.loads(row) for row in Path("replies.jsonl").read_bytes().splitlines()]
assert len(set(q["case"] for q in queries)) == 56
print("case", "events", "stream", "identity", "binding", "gap", sep="\t")
for q, a in zip(queries, answers, strict=True):
    assert q["case"] == a["case"]
    ref, seen = q["reference"], q["observed"]
    assert a["step_error"] is None
    assert "unknown field `bindings`" in a["extension_error"]
    assert a["decoder_error"].startswith("trial-counts-v1 record:")
    assert a["retained_gap"] == {k: seen["gap"][k] for k in ("reason", "location")}
    changed = [
        ref["events"] != seen["events"],
        "".join(ref["events"]) != "".join(seen["events"]),
        q["expected_identity"] != seen["identity"],
        ref["binding"] != seen["binding"],
        ref["gap"] != seen["gap"],
    ]
    keys = ["event_diff", "stream", "identity_diff", "binding_diff", "gap_diff"]
    assert [bool(a[k]) for k in keys] == changed, q["case"]
    print(a["case"], *map(int, changed), sep="\t")
