"""Serial control and offline audit. All paths refer to the isolated container."""
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

root = Path.cwd()
out = root / "results"
binary = root / "probe/target/debug/binding"
site = "src/itsdangerous/serializer.py"
arms = "original repeat equivalent fault protected repair alias".split()
mode = sys.argv[1]
elapsed = 0


def invoke(arm, key, args, data=None, expected=0):
    global elapsed
    start = time.time_ns()
    run = subprocess.run(args, cwd=arm, input=data, capture_output=True, timeout=20,
                         env=dict(os.environ, PYTHONPATH="src:tests:/trial/tools/py"))
    end = time.time_ns()
    elapsed += end - start
    if mode == "live":
        (out / (key + ".out")).write_bytes(run.stdout)
        (out / (key + ".err")).write_bytes(run.stderr)
        with (out / "commands").open("a") as log:
            print(json.dumps([key, arm, args, start, end, run.returncode]), file=log)
    assert elapsed <= 180_000_000_000
    if isinstance(expected, str):
        assert run.returncode != 0 and expected in run.stderr.decode(), run.stderr
    else:
        assert run.returncode == expected, run.stderr
    return run.stdout


def inventory(arm, receipts):
    files = {f: digest for digest, f in (line.split() for line in Path(f"logs/{arm}.sha").read_text().splitlines())}
    names = {"want_bytes": [], "unsign": []}
    for path, digest in files.items():
        content = Path(arm, path).read_bytes()
        assert hashlib.sha256(content).hexdigest() == digest
        if path.endswith(".py"):
            for node in ast.walk(ast.parse(content)):
                if isinstance(node, ast.FunctionDef) and node.name in names and not node.decorator_list:
                    names[node.name].append([path, node.lineno])
    for receipt in receipts:
        items = receipt["inventory"]
        assert {k: v["sha256"] for k, v in items["files"].items()} | items["references"] == files
        assert receipt["visited"] <= 11 and receipt["direct_hops"] == 1
        assert items["pack_sha256"] == "5875c6ac8a24e219ce7e2a9f0887ac96183da3a7166ca378d140d7fe58116ed7"
    assert any(e["call"]["owner"] == "TestSerializer.test_file" and e["call"]["line"] == 119
               for e in receipts[0]["calls"]["alternatives"])
    return names


def collect(key, arm):
    def read(label, args, status=0):
        name = key + "-" + label
        if mode == "live":
            return invoke(arm, name, args, expected=status)
        return (out / (name + ".out")).read_bytes()

    receipts = [json.loads(read(name, ["/trial/tools/core", "deconvolute", "discover", "--lang",
                "python", "--root", ".", "--source-root", "src", "--test-root", "tests",
                "--reference", "pyproject.toml", "--file", site, "--function", name, "--line", line]))
                for name, line in [("load", "347"), ("loads", "330")]]
    names = inventory(arm, receipts)
    snapshot = receipts[0]["snapshot"]
    attempt = key + "-" + snapshot
    trace = json.loads(read("observe", ["python3", "-P", "/kit/observe.py", attempt,
                                        "convert" if arm == "alias" else "want_bytes"]))
    tests = read("tests", ["python3", "-m", "pytest", "-n", "2", "-q", "-p", "no:cacheprovider",
                           "tests"], int(arm == "protected"))
    assert (b"42 passed" if arm == "repair" else b"41 passed") in tests
    assert (b"test_bad_stream_is_consumed - assert 0 == 3" in tests) == (arm == "protected")
    assert inventory(arm, receipts) == names
    return dict(attempt=attempt, snapshot=snapshot, trace=trace, names=names, discovery=receipts)


def compare(key, packet, error=0):
    raw = invoke(".", key, [str(binary)], json.dumps(packet).encode(), error)
    if error:
        print(key, "blocked", error)
        return
    if mode != "live":
        assert raw == (out / (key + ".out")).read_bytes()
    return json.loads(raw)["rows"]


def check(key, arm, packet, rows):
    names = packet["names"]
    assert names["unsign"] == [["src/itsdangerous/signer.py", 244], ["src/itsdangerous/timed.py", 72],
                               ["tests/providers.py", 9]]
    assert names["want_bytes"] == [["src/itsdangerous/encoding.py", 11], ["tests/providers.py", 4]]
    oracle = Path("logs", ("original" if arm == "alias" else arm) + "-plain.out").read_text().splitlines()
    assert len(rows) == 4
    assert rows[3]["history"] == rows[1]["history"]
    for i, row in enumerate(rows):
        history = row["history"]
        data, start, *positions, result, cursor = history
        size = len(bytes.fromhex(data))
        assert start == 0 and (size == 29 if i == 0 else data == "626164")
        offset = 3 if i == 3 else 3 * i
        assert oracle[offset:offset+3] == [f"start 0 {size}", " ".join(map(str, result)), f"cursor {cursor}"]
        assert positions == [cursor] * 4
        assert [c["edge"]["call"]["line"] for c in row["calls"]] == [349, 349, 336, 341]
        assert row["calls"][2]["observed"] == names["want_bytes"][int(i == 3)]
        assert row["binding_conflict"] == (i == 3)
        gap = row["dispatch"]
        assert gap["alternatives"] == names["unsign"] and not row["complete"]
        assert gap["observed"] == names["unsign"][2 if i == 2 else 0]
        assert gap["affects"] == ["signer selection", "return or error"]
        expected = "binding conflict" if i == 3 else "open dispatch"
        if key == "original":
            expected = "reference only"
        if arm in ("fault", "protected"):
            expected = "refuse difference"
        assert row["decision"] == expected
    print(key, [r["history"][-1] for r in rows], [r["decision"] for r in rows])


def challenge(packet):
    solo = copy.deepcopy(packet)
    solo["trace"]["cases"] = [solo["trace"]["cases"][1]]
    row, = compare("single", solo)
    assert not row["complete"] and len(row["dispatch"]["alternatives"]) == 3
    assert row["dispatch"]["observed"] == packet["names"]["unsign"][0] and not row["binding_conflict"]
    for change in ["stale snapshot", "stale attempt", "use span", "order", "missing state", "missing runtime"]:
        bad = copy.deepcopy(packet)
        events = bad["trace"]["cases"][1]["events"]
        if change == "stale snapshot":
            bad["discovery"][1]["snapshot"] = "stale"
        elif change == "stale attempt":
            bad["trace"]["attempt"] = "other"
        elif change == "use span":
            events[0][0] = None
        elif change == "order":
            events.reverse()
        elif change == "missing state":
            events[0][2] = None
            bad["reference"] = [{"history": [s["data"], s["start"], *[e[2] for e in s["events"]],
                                          s["result"], s["cursor"]]} for s in bad["trace"]["cases"]]
        else:
            bad["trace"] = {"attempt": bad["attempt"]}
        compare(change.replace(" ", "-"), bad, change)


reference = None
for key in arms:
    arm = "original" if key == "repeat" else key
    started = time.monotonic_ns()
    packet = collect(key, arm)
    packet["reference"] = reference
    rows = compare(key, packet)
    check(key, arm, packet, rows)
    if mode == "live":
        wall = time.monotonic_ns() - started
        test, = [c for c in map(json.loads, (out / "commands").read_text().splitlines()) if c[0] == key + "-tests"]
        print(key, "non-test ns", wall - (test[4] - test[3]))
    if key == "original":
        challenge(packet)
        reference = rows
    if key == "repeat":
        assert [r["calls"] for r in reference] == [r["calls"] for r in rows]
