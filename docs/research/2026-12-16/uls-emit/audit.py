"""Join build outputs to each preflight, worker result, loader digest and V8 execution."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

if not __debug__:
    raise RuntimeError("The audit requires enabled assertions")
logs = Path("logs")
main = "dist/src/v4.js"
suite = "dist/src/test/v4.test.js"
retired = "dist/src/test/retired.test.js"
failure = "dist/src/test/failure.test.js"
revisions = {"fault": "7cba1bf009629baa5f238beafb99e5412377fad4",
             "added": "c17b36d2b5699e43c2e1c09e3e0eddafee5f1ba0",
             "fixed": "4529355d2a48aa35dc8254e4bbc174853185952e"}
arms = "warm silent stale added fixed old missing early late recover restore".split()


def read(path):
    return json.loads(path.read_bytes())


def rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def files(directory):
    return {str(p.relative_to(directory)): digest(p) for p in directory.rglob("*") if p.is_file()}


def origin(arm):
    if arm in {"warm", "silent", "stale"}:
        return "fault"
    if arm in {"added", "early", "late", "recover"}:
        return "added"
    return "fixed"


def counts(text, passed, failed):
    assert f"pass {passed}\n" in text and f"fail {failed}\n" in text
    assert f"tests {passed + failed}\n" in text and "skipped 0\n" in text
    if failed:
        assert "actual: [ 0, 0 ]" in text and "failure.test.js" in text
        assert "expected: [ 64, 128 ]" in text


trees = {p.name: files(p) for p in Path("truth").iterdir()}
regression = digest(Path("frozen/ts/regression"))
assert trees["fixed"][failure] == "397872ef3828ed98f9befae52fb42f7cfadd7b497526a0b73bd8445187100dee"


def controls():
    raw = rows(logs / "truth/log")
    assert len(raw) == 8
    for name in ["reference", "fault", "added", "fixed"]:
        source = files(Path("frozen/ts/base"))
        if name in {"fault", "added"}:
            source["src/v4.ts"] = digest(Path("frozen/ts/fault"))
        if name in {"added", "fixed"}:
            source["src/test/failure.test.ts"] = regression
        assert {k: v for k, v in trees[name].items() if not k.startswith("dist/")} == source
        assert [x[1] for x in raw if x[0] in {name + "-build", name}] == [0, int(name == "added")]
        counts((logs / "truth" / (name + ".out")).read_text(), 11 if name == "fixed" else 10,
               int(name == "added"))


def tests(name):
    return {k: v for k, v in trees[name].items() if k.endswith(".test.js")}


blocked = {"old": "No fresh emit ", "missing": "Missing output ", "early": "Changed output "}
used = set()
last_test = {}


def code(arm):
    return 2 if arm in blocked else int(arm in {"added", "recover"})


def check_build(stage, path, arm, name, cwd, disk, start, end):
    proof = read(path / "preflight.json")
    key = proof["build"]
    assert key not in used, "repeated build"
    used.add(key)
    evidence = stage / (key + ".json")
    record = read(evidence)
    assert record["id"] == key and record["cwd"] == cwd and record["compiler"] == "5.0.4"
    assert start // 10**6 <= record["started"] <= record["ended"] <= end // 10**6
    assert last_test.get(cwd, 0) <= record["started"], "older than preceding worker call"
    assert disk["dist/.emit.json"] == digest(evidence), "worker manifest mismatch"
    required = tests(name)
    emitted = required.copy()
    roots = {f for f in trees[name] if f.startswith("src/") and f.endswith(".ts")}
    if arm == "old":
        roots.remove("src/test/failure.test.ts")
        emitted.pop(failure)
    assert sorted(record["roots"]) == sorted(roots)
    assert record["tests"] == emitted, "compiler bytes differ from independent build"
    assert proof["expected"] == sorted(required)
    seen = required if arm not in blocked else ({failure: required[suite]} if arm == "early" else {})
    assert proof["seen"] == seen
    reason = blocked[arm] + failure if arm in blocked else "matched"
    assert proof["result"] == reason
    return reason


def inventory(arm, name, after):
    target = trees[name].copy()
    if arm == "silent":
        target[retired] = target[suite]
    if arm == "stale":
        target[failure] = trees["fixed"][failure]
    if arm == "missing":
        target.pop(failure)
    if arm == "early" or arm == "late" and after:
        target[failure] = target[suite]
    return target


def check_result(path, arm, reason, direct=False):
    out = (path / ("tests.out" if direct else "out")).read_text()
    if arm in blocked:
        err = (path / ("tests.err" if direct else "err")).read_text()
        assert not out and err.strip() == reason
        assert not (path / "load.jsonl").exists() and not list(path.glob("v8/*.json"))
    else:
        passed = 20 if arm == "late" else 11 if arm in {"fixed", "restore"} else 10
        counts(out, passed, code(arm))


def held(stage, n):
    moved = list(stage.glob("held.*"))
    assert len(moved) == n
    assert all(digest(p) == trees["fixed"][failure] for p in moved)


def direct(arm):
    name = origin(arm)
    folder = Path("plain") / arm
    stage = logs / ("plain-" + arm)
    build, test = rows(stage / "log")
    assert build[:2] == ["build", 0] and test[:2] == ["tests", code(arm)]
    assert build[3] <= test[2] and build[5][-1] == "build" and test[5][-1] == "tests"
    assert build[4] == test[4] == "/trial/" + str(folder)
    disk = files(folder)
    reason = check_build(stage, stage, arm, name, build[4], disk, build[2], build[3])
    del disk["dist/.emit.json"]
    assert disk == inventory(arm, name, True), (arm, "unexpected contents")
    check_result(stage, arm, reason, True)
    held(stage, int(arm == "missing"))
    return reason


def execution(path, call, expected):
    loads, runs, starts = {}, set(), {}
    for pid, event, *args in rows(path / "load.jsonl"):
        if event == "start":
            starts[pid] = args[0]
        if event == "load":
            name, sha = args
            assert name.startswith("dist/") and expected[name] == sha, "unexpected loaded bytes"
            assert (pid, name) not in loads
            loads[pid, name] = sha
    prefix = "file://" + call["cwd"] + "/"
    for report in path.glob("v8/coverage-*.json"):
        _, pid, stamp, _ = report.name.split("-")
        assert call["start"] // 10**6 <= int(stamp) <= call["end"] // 10**6
        for item in read(report)["result"]:
            if item["url"].startswith(prefix):
                top = item["functions"][0]["ranges"][0]
                if top["startOffset"] == 0 and top["count"] > 0:
                    runs.add((int(pid), item["url"][len(prefix):]))
    assert loads and runs == set(loads), "load/coverage mismatch"
    paths = []
    for pid, name in runs:
        if name.endswith(".test.js"):
            assert starts[pid][-1] == call["cwd"] + "/" + name and (pid, main) in runs
            paths.append(name)
    return sorted(paths)


def worker(path, outer, arm):
    call = read(path / "call.json")
    assert str(call["start"]) == path.name and call["stage"] == arm
    assert outer[2] <= call["start"] < call["end"] <= outer[3]
    side, number = Path(call["cwd"]).parts[-3:-1]
    assert side in {"base-run", "step-run"} and number in {"w1", "w2"}
    assert call["cwd"] == f"/trial/work/emit/{side}/{number}/tree"
    if side == "base-run":
        arm = "base"
    assert call["argv"] == ["python3", "/kit/select_tests.py", arm]
    name = "reference" if arm == "base" else origin(arm)
    disk = call["files"]
    reason = check_build(path.parent, path, arm, name, call["cwd"], disk, outer[2], call["start"])
    last_test[call["cwd"]] = call["end"] // 10**6
    before = {k: v for k, v in inventory(arm, name, False).items() if k.startswith("dist/")}
    changed = disk[main] != before[main]
    before[main] = disk[main]
    assert disk == {**before, "dist/.emit.json": disk["dist/.emit.json"]}
    assert call["stable"] == (arm != "late")
    if arm not in blocked:
        if arm == "late":
            before[failure] = before[suite]
        assert execution(path, call, before) == sorted(tests(name))
    if changed:
        assert arm not in blocked and call["code"] in (0, 1)
        return side, number, "changed-" + str(call["code"])
    assert call["code"] == code(arm)
    check_result(path, arm, reason)
    return side, number, "baseline"


def native(arm):
    stage = logs / arm
    name = origin(arm)
    outer, = rows(stage / "log")
    assert outer[5][-4:] == ["--work", "/trial/work/emit", "--workers", "2"]
    verdict = read(stage / "snapshot/specs/trial/verdict.json")
    assert verdict["revision"] == revisions[name]
    assert read(stage / "inputs.json") == {k: v for k, v in trees[name].items() if k.startswith("src/")}
    failed = bool(code(arm))
    assert outer[:2] == ["check", int(failed)]
    assert verdict["result"] == ("refused" if failed else "accepted")
    if failed:
        assert "tests do not pass" in verdict["reasons"][0]
    calls = Counter(worker(p.parent, outer, arm) for p in sorted(stage.glob("*/call.json")))
    manifests = {p.stem for p in stage.glob("????????-????-????-????-????????????.json")}
    assert len(manifests) == sum(calls.values()) and manifests <= used
    for side in ["base-run", "step-run"]:
        raw = read(stage / (side + ".json"))
        source = "reference" if side == "base-run" else name
        assert raw["source_files_sha256"]["src/v4.ts"] == trees[source]["src/v4.ts"]
        stopped = failed and side == "step-run"
        assert bool(raw["void"]) == stopped
        assert sorted(w["worker"] for w in raw["workers"]) == [1, 2]
        fresh = [m for m in raw["mutants"] if not m["reused_from"]]
        reused = len(raw["mutants"]) - len(fresh)
        if stopped:
            assert not fresh
        else:
            assert len(raw["mutants"]) == 20
        baseline = 0
        for w in raw["workers"]:
            number = "w" + str(w["worker"])
            if stopped:
                assert w["stopped"] and w["closing_baseline_passed"] is None
                assert "exit Some(" + str(code(arm)) + ")" in w["stopped"]
                n = 1 + int(bool(w.get("retried")))
            else:
                assert w["closing_baseline_passed"] and not w.get("retried")
                n = 2
            assert calls[side, number, "baseline"] == n
            baseline += n
            classes = Counter(m["class"] for m in fresh if m["worker"] == w["worker"])
            assert w["mutants_run"] == sum(classes.values())
            assert calls[side, number, "changed-0"] == classes["survived"]
            assert calls[side, number, "changed-1"] == classes["killed"]
    held(stage, baseline if arm == "missing" else 0)
    return verdict["result"], sum(calls.values()), baseline, len(fresh), reused, round((outer[3]-outer[2])/1e9, 2)


if __name__ == "__main__":
    controls()
    for arm in sys.argv[1:] or arms:
        assert arm in arms
        print(arm, direct(arm), *native(arm))
