"""Live serial controller or offline validation against the archived outputs."""
from collections import Counter
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

live = sys.argv[1] == "live"
out = Path("records")
old = Path("prev/results")
signer = "itsdangerous.signer.Signer"
focused = ("test_file", "test_loads_unsafe", "test_signer_cls", "test_fallback_signers")
choices = ["signed", "alternate", "invalid"]
digest = lambda data: hashlib.sha256(data).hexdigest()


def invoke(key, args, cwd=".", data=None, status=0, **env):
    dest = out / (key + ".out")
    if live or data:
        start = time.time_ns()
        run = subprocess.run(args, cwd=cwd, input=data, capture_output=True, timeout=20,
                             env=dict(os.environ, **env))
        end = time.time_ns()
        if live:
            assert not dest.exists()
            dest.write_bytes(run.stdout)
            (out / (key + ".err")).write_bytes(run.stderr)
            with (out / "commands").open("a") as log:
                print(json.dumps([key, args, cwd, env, start, end, run.returncode]), file=log)
        else:
            assert run.stdout == dest.read_bytes()
        assert run.returncode == status, (key, run.stderr, run.stdout[-800:])
    return dest.read_bytes()


def suite(key, arm):
    origin = json.loads((old / (arm + "-loads.out")).read_bytes())
    files = origin["inventory"]
    assert files["pack_sha256"] == "5875c6ac8a24e219ce7e2a9f0887ac96183da3a7166ca378d140d7fe58116ed7"
    edge, = [e for e in origin["calls"]["outgoing"] if e["call"]["spelling"] == "signer.unsign"]
    assert edge["resolver"] == "unresolved" and edge["call"]["line"] == 341
    trial = digest((key + origin["snapshot"]).encode() + b"".join(
        Path("/kit", f).read_bytes() for f in ("witness.py", "test_choices.py", "study.py", "binary.sha256")))
    def verify():
        for path, sha in files["references"].items() | {(p, f["sha256"]) for p, f in files["files"].items()}:
            assert digest(Path(arm, path).read_bytes()) == sha
    verify()
    args = ["python3", "-m", "pytest", "-n", "2", "-q", "--rootdir=.", "-p", "no:cacheprovider",
            "-p", "witness", "tests", "/kit/test_choices.py"]
    log = invoke(key, args, arm, status=int(key == "protected"), ATTEMPT=trial, TRACE=str(int(key != "plain")),
                 PYTHONPATH="src:tests:/kit:/trial/tools/py")
    verify()
    assert (b"45 passed" if key == "repair" else b"44 passed") in log
    prior = (old / (arm + "-tests.out")).read_bytes()
    assert (b"42 passed" if key == "repair" else b"41 passed") in prior
    for text in [log, prior]:
        assert (b"test_bad_stream_is_consumed - assert 0 == 3" in text) == (key == "protected")
    rows = []
    for worker in ["gw0", "gw1"]:
        for line in (out / (trial + "." + worker)).read_text().splitlines():
            row = json.loads(line)
            assert row["attempt"] == trial and row["worker"] == worker
            assert (row["result"] == "passed") == (key != "protected" or row["test"] != "test_bad_stream_is_consumed")
            rows.append(row)
    assert len({r["node"] for r in rows}) == len(rows) == 44 + (arm in ("protected", "repair"))
    separate = list(map(json.loads, (out / (trial + ".pytest")).read_text().splitlines()))
    assert sorted(separate) == sorted([r["node"], r["result"]] for r in rows)
    for r in rows:
        r["reported"] = dict(separate)[r["node"]]
    return trial, sorted(rows, key=lambda r: r["node"]), edge["call"]


def read(key, packets):
    result = json.loads(invoke(key, ["/trial/probe/target/debug/binding"], data=json.dumps(packets).encode()))
    for r, p in zip(result, packets, strict=True):
        assert not r["complete"] and r["test"] == p["test"] and r["node"] == p["node"]
        assert r["names"] == p["names"] and len(r["names"]) == 4 and r["use"] == p["use"]
        assert r["affects"] == ["signer selection", "return or error"]
    return result


def challenges(packets):
    invalid = []
    for reason in ["missing worker", "wrong attempt", "receiver sequence", "receiver sequence",
                   "changed configuration", "cursor evidence"]:
        packet = copy.deepcopy(packets["alternate" if len(invalid) in (2, 3) else "signed"])
        item = packet["worker"]["loads"][0]
        if len(invalid) == 0:
            packet["worker"] = None
        elif len(invalid) == 1:
            packet["worker"]["attempt"] = "previous"
        elif len(invalid) == 2:
            item["calls"].reverse()
        elif len(invalid) == 3:
            item["calls"].pop(0)
        elif len(invalid) == 4:
            item["configured"].pop()
        else:
            packet["reference"] = item["cursor"] = item["end"] = None
        invalid.append((packet, reason))
    results = read("challenges", [p for p, _ in invalid])
    assert [r["gap"] for r in results] == [reason for _, reason in invalid]
    assert all("decision" not in r and r["test"] == "passed" for r in results)


def compare(key, arm, trial, rows, use):
    names = json.loads((old / (arm + ".out")).read_bytes())["rows"][0]["dispatch"]["alternatives"]
    packets = {}
    counts = Counter()
    for row in rows:
        test = row["test"]
        if test not in (*focused, "test_choice"):
            continue
        slot = row["node"].split("[")[-1][:-1] if test == "test_choice" else row["node"]
        stream = slot in choices
        counts[test] += 1
        if test == "test_file":
            row = dict(row, loads=row["loads"][:1])
        packets[slot] = dict(worker=row, node=row["node"], test=row["reported"], attempt=trial, names=names,
            use=use, span=[use[x] for x in ("line", "column", "end_line", "end_column")],
            stream=stream, reference=29 if slot == "signed" else 3,
            choices=[signer] + ([] if slot == "invalid" else ["providers.Other"]) if stream else None)
    assert counts == Counter({**dict.fromkeys(focused, 2), "test_choice": 3}), counts
    if key == "original":
        single, = read("single", [packets["signed"]])
        assert single["unused"] == ["providers.Other"] and single["decision"] == "sample only"
        challenges(packets)
    results = read(key + "-dispatch", list(packets.values()))
    for slot, r in zip(packets, results, strict=True):
        assert "gap" not in r, (slot, r)
        load = r["observation"]
        calls = load["calls"]
        first = calls[0]
        if slot in choices:
            assert load["exit"] == ("BadSignature" if slot == "invalid" else "returned")
            assert [c["receiver"] for c in calls] == [signer] + (["providers.Other"] if slot == "alternate" else [])
            assert r["unused"] == (["providers.Other"] if slot == "signed" else [])
            assert load["cursor"] == (0 if arm in ("fault", "protected") else packets[slot]["reference"])
            assert r["decision"] == ("refuse cursor difference" if arm in ("fault", "protected") else "sample only")
        elif "test_fallback_signers" in slot:
            assert [c["exit"] for c in calls] == ["BadSignature", "returned"]
            assert [c["digest"].removeprefix("openssl_") for c in calls] == ["sha1", "sha256"]
            assert all(c["method"] == names[0] and c["receiver"] == signer for c in calls)
        elif "test_signer_cls" in slot:
            assert first["receiver"].endswith(".<locals>.Other") and first["method"] == names[0]
            assert first["derivation"] == "hmac"
        elif "test_loads_unsafe" in slot:
            assert first["method"] == names[3] and first["receiver"].endswith(".<locals>.BadUnsign")
            assert len(calls) == 1 and first["exit"] == "BadSignature"
        else:
            assert first["receiver"] == signer and first["method"] == names[0]
            assert load["cursor"] is not None and first["derivation"] == "django-concat"
    print(key, len(rows), len(results), [packets[s]["worker"]["loads"][0]["cursor"] for s in choices])
    return results


for key in "plain original repeat equivalent fault protected repair".split():
    arm = "original" if key in ("plain", "repeat") else key
    trial, rows, use = suite(key, arm)
    identities = {r["node"]: r["result"] for r in rows if r["test"] != "test_bad_stream_is_consumed"}
    if key == "plain":
        baseline = identities
        assert all(not r["loads"] for r in rows)
        continue
    assert identities == baseline
    results = compare(key, arm, trial, rows, use)
    if key == "original":
        reference = results
    if key == "repeat":
        assert results == reference
commands = [json.loads(line) for line in (out / "commands").read_text().splitlines()]
print("command ns", [r[5] - r[4] for r in commands])
