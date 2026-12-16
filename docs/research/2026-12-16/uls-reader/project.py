"""Extract observations, then isolate the intervention and native keys."""
import hashlib
import json
from pathlib import Path
import random

used = set()
table = {}
overlay = {}


def raw(p):
    used.add(p)
    return p.read_bytes()


def get(p):
    return json.loads(raw(p))


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


def compact(obj):
    return json.dumps(obj, separators=(",", ":"), sort_keys=True)


def project(folder, source, check):
    call = get(folder / "call.json")
    cwd = call["cwd"]
    assert str(call["start"]) == folder.name
    loads, coverage = [], []
    if (folder / "load.jsonl").exists():
        for line in raw(folder / "load.jsonl").splitlines():
            pid, event, *args = json.loads(line)
            if event == "load" and args[0].endswith(".test.js"):
                loads.append([pid, *args])
    for p in sorted(folder.glob("v8/coverage-*.json")):
        _, pid, stamp, _ = p.name.split("-")
        for script in get(p)["result"]:
            if script["url"].endswith(".test.js"):
                path = script["url"].removeprefix("file://" + cwd + "/")
                coverage.append([int(pid), path, int(stamp), script["functions"][0]["ranges"][0]])
    build = None
    if (folder / "preflight.json").exists():
        key = get(folder / "preflight.json")["build"]
        build = raw(folder.parent / (key + ".json")).decode()
    worker = sha(cwd)
    return dict(worker=worker, start=call["start"], end=call["end"], check=check,
                source=source, build=build, manifest=call["files"].get("dist/.emit.json"),
                loads=loads, coverage=coverage,
                anchor=sha(compact([worker, call["start"], loads])))


def sources(stage, side, worker):
    if stage.parts[0] == "E":
        files = get(stage / f"{side}-{worker}.json")
    elif side == "base-run":
        files = [str(p.relative_to("frozen/ts/base")) for p in Path("frozen/ts/base/src/test").glob("*.test.ts")]
    else:
        files = get(stage / "inputs.json")
    return sorted(p if p.startswith("src/") else "src/" + p for p in files if p.endswith(".test.ts"))


for study in "EFG":
    for stage in sorted(Path(study, "logs").glob("*")):
        if not (stage / "step-run.json").exists():
            continue
        command = get(stage / "log")
        label = study + "/" + stage.name
        receipt = json.loads((stage / "step-run.json").read_bytes())
        verdict = json.loads((stage / "snapshot/specs/trial/verdict.json").read_bytes())
        reused = sum(bool(m["reused_from"]) for m in receipt["mutants"])
        fresh = sum(w["mutants_run"] for w in receipt["workers"])
        assert len(receipt["mutants"]) == reused + fresh
        assert command[1] == int(verdict["result"] == "refused")
        overlay[label] = [verdict["result"], bool(receipt["void"]), fresh, reused]
        for p in sorted(stage.glob("*/call.json")):
            call = get(p)
            side, worker = Path(call["cwd"]).parts[-3:-1]
            assert side in {"base-run", "step-run"} and worker in {"w1", "w2"}
            row = project(p.parent, sources(stage, side, worker), command[2:4])
            table[str(p.parent)] = (row, [label, side, worker, call["code"]])

assert len(overlay) == 29 and len(table) == 421
print("distinct projected source files and bytes", len(used), sum(p.stat().st_size for p in used))
print("calls", len(table), "attempts", len(overlay))
Path("overlay.json").write_text(compact(overlay))


def first(stage):
    return next(row for row, key in table.values() if key[:3] == ["G/" + stage, "step-run", "w1"])


def extra(name, original, **patch):
    table[name] = (dict(first(original), **patch), None)


for dest, donor in [("fixed", "restore"), ("added", "recover")]:
    for field in ("source", "build", "manifest", "loads", "anchor", "coverage"):
        extra(f"{dest}-drop-{field}", dest, **{field: None})
    for field in ("build", "loads", "coverage"):
        extra(f"{dest}-swap-{field}", dest, **{field: first(donor)[field]})

late = first("late")
key = "dist/src/test/failure.test.js"
other, = [load for load in first("recover")["loads"] if load[1] == key]
original, = [load for load in late["loads"] if load[1] == key]
assert original[:2] == other[:2] and original[2] != other[2]
assert first("recover")["worker"] == late["worker"]
assert json.loads(late["build"])["tests"][key] == other[2]
print("same worker, PID and path", original[:2], "different digests", original[2], other[2])
extra("same-pid", "late", loads=[other if r == original else r for r in late["loads"]])
extra("partial", "late", coverage=[r for r in late["coverage"] if r[1] == key])
order = list(table)
assert len(order) == 441
random.Random(226).shuffle(order)
with open("input", "w") as stream, open("key", "w") as expected:
    for name in order:
        row, metadata = table[name]
        print(compact(row), file=stream)
        print(compact([name, metadata]), file=expected)
