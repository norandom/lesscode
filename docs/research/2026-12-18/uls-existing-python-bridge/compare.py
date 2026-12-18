"""Read-only contract comparison for frozen R393 and R365 evidence."""

from hashlib import sha256
from json import dumps, loads
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R393 = ROOT / "uls-python-fail-prefix/evidence"
R365 = ROOT / "uls-compact-receipt/evidence/repair.evidence.json"
PINS = {
    "candidate.json": "0ec3e67c4cb84834c36aaa715041119fb0a1ca45b74de1635ba66a0d16d979b6",
    "manifest.json": "9713da7f580d6abd9ad9616a2d03d93956e595bac4c9e8afd88c1182526d2e3f",
    "worker-base.json": "82faab533b4d226480c4127f2846bd07eb682d72a2ef0ae86b3f58d9e53b8322",
    "worker-step.json": "a6260b765a6a9544885aa75f1bb1d40a8f5c5490d699ed1386bc37117ba421ef",
    "native-base.json": "d1a26576ba55ee458905f421bdcf8e57c6b572e3173a593eff29e94559b95de1",
    "native-step.json": "75c4dc64f576ed92540bc9975f574b17b897daf6fe9a37f52cafc7450e7194d3",
}
R365_PIN = "f1d6cae72379e75abaaa51e8356e64090f469dea45d0b55403d1807c48c81c19"


def read_pinned(path: Path, expected: str):
    raw = path.read_bytes()
    actual = sha256(raw).hexdigest()
    assert actual == expected, f"identity changed: {path}"
    return loads(raw)


data = {name: read_pinned(R393 / name, digest) for name, digest in PINS.items()}
candidate, manifest = data["candidate.json"], data["manifest.json"]
accepted = read_pinned(R365, R365_PIN)
compact = accepted["criteria"][0]["observation"]["shared"]
assert candidate["schema"] == compact["schema"] == "uls-shared-v2"
assert candidate["language"] == compact["language"] == "python"
assert candidate["run"] == manifest["attempt_id"]
assert candidate["status"] == "partial" and candidate["open"]

sides = {}
for side in ("base", "step"):
    worker = data[f"worker-{side}.json"]
    native = data[f"native-{side}.json"]
    local = candidate["sides"][side]
    assert worker["attempt_id"] == candidate["run"]
    assert worker["source_sha256"] == local["source"]["more_itertools/more.py"]
    assert worker["test_sha256"] == local["source"]["tests/test_more.py"]
    assert worker["source_sha256"] == manifest["source_sha256"][side]
    assert worker["test_sha256"] == manifest["test_sha256"]
    sides[side] = {
        "worker_frames": len(worker["calls"]),
        "native_complete": native["complete"],
        "candidate_test_digest": local["test"],
        "candidate_call_pointer": local["calls"],
        "candidate_references": len(local["references"]),
        "worker_frame_fields": sorted(worker["calls"][0]),
        "compact_reference_count": len(compact["sides"][side]["references"]),
        "compact_call_pointer": compact["sides"][side]["calls"],
    }

result = {
    "input_sha256": {**PINS, "r365-repair.evidence.json": R365_PIN},
    "r393_attempt": candidate["run"],
    "r365_attempt": compact["run"],
    "test_source_matches_r365": candidate["sides"]["base"]["source"]["tests/test_more.py"]
    == compact["sides"]["base"]["source"]["tests/test_more.py"],
    "sides": sides,
    "open_obligations": [f"{item['side']}:{item['kind']}" for item in candidate["open"]],
    "verdict": "cannot-directly-enter-r365-ordinary-reader",
    "missing_inputs": [
        "ordinary checked test digest on both sides",
        "R365 invocation call arrays and pointers on both sides",
        "independent loaded-artifact identity hashes on both sides",
        "independent ordered-effect stream and hashes on both sides",
        "exact reviewed policy for the R393 original test",
        "protected repair and complete checked side",
    ],
    "reuse": "R393 source, test source, native proposals, worker frames and attempt identity remain usable as partial evidence; no new Python execution follows from this preflight alone",
}
(Path(__file__).parent / "result.json").write_text(dumps(result, indent=2) + "\n")
print(result["verdict"])
