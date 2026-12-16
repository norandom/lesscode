"""Compare the declared revision to independent build, loader, V8 and suite evidence."""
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
arms = ["warm", "silent", "stale", "added", "fixed", "missing", "restore"]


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
    if arm in {"added", "substitute"}:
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


def outcome(policy, arm):
    if arm == "missing" and policy == "list":
        return 2
    return int(arm == "added")


def plain(policy, arm):
    folder = Path("plain") / (policy + "-" + arm)
    group = arm if arm in {"missing", "restore", "substitute"} else "normal"
    trace = logs / ("plain-" + policy + "-" + group)
    records = [x for x in rows(trace / "log") if x[0] in {arm, arm + "-build"}]
    code = outcome(policy, arm)
    assert [r[1] for r in records] == [0, code]
    assert all(r[4] == "/trial/" + str(folder) for r in records)
    actual = files(folder)
    target = trees[origin(arm)].copy()
    if arm == "missing":
        assert digest(trace / "missing.js") == target.pop(failure)
    if arm == "substitute":
        target[failure] = target[suite]
        assert target[failure] != trees["added"][failure]
    if policy == "list" and arm == "silent":
        target[retired] = target[suite]
    if policy == "list" and arm == "stale":
        target[failure] = trees["fixed"][failure]
    assert actual == target, (policy, arm, "unexpected file inventory or contents")
    out = (trace / (arm + ".out")).read_text()
    if code == 2:
        assert not out and "Missing required output " + failure in (trace / (arm + ".err")).read_text()
    else:
        passed = 20 if arm == "substitute" else 11 if arm in {"fixed", "restore"} else 10
        counts(out, passed, code)
    return sum((row[3] - row[2]) / 1e9 for row in records)


def modules(path, call):
    loaded, executed = {}, set()
    for pid, event, *args in rows(path / "load.jsonl"):
        if event == "load":
            name, sha = args
            assert name.startswith("dist/") and call["files"][name] == sha
            loaded[pid, name] = sha
    prefix = "file://" + call["cwd"] + "/"
    for report in (path / "v8").glob("coverage-*.json"):
        _, pid, stamp, _ = report.name.split("-")
        assert call["start"] // 1000000 <= int(stamp) <= call["end"] // 1000000
        for item in read(report)["result"]:
            if item["url"].startswith(prefix):
                top = item["functions"][0]["ranges"][0]
                if top["startOffset"] == 0 and top["count"] > 0:
                    executed.add((int(pid), item["url"][len(prefix):]))
    assert loaded and executed == set(loaded), (path, "load/coverage mismatch")
    return {name: loaded[pid, name] for pid, name in executed}


def worker(path, outer, policy, arm):
    call = read(path / "call.json")
    assert str(call["start"]) == path.name and call["stage"] == path.parent.name
    assert outer[2] <= call["start"] < call["end"] <= outer[3] and call["stable"]
    side, number = Path(call["cwd"]).parts[-3:-1]
    assert call["cwd"] == f"/trial/work/{policy}/{side}/{number}/tree"
    assert call["argv"] == ["/bin/sh", f"/kit/{policy}.sh", "tests"]
    candidate = side == "step-run"
    name = origin(arm) if candidate else "reference"
    required = tests(name)
    selected = required.copy()
    disk = {k: v for k, v in call["files"].items() if k.endswith(".test.js")}
    if candidate and arm == "missing":
        selected.pop(failure)
    allowed = selected.copy()
    if candidate and policy == "list":
        if arm == "silent":
            allowed[retired] = required[suite]
        if arm == "stale":
            allowed[failure] = trees["fixed"][failure]
    assert disk == allowed, (path, disk, allowed)
    code = outcome(policy, arm) if candidate else 0
    if code == 2:
        assert call["code"] == 2 and not (path / "load.jsonl").exists()
        assert not (path / "out").read_bytes()
        assert not list(path.glob("v8/*.json"))
        assert "Missing required output " + failure in (path / "err").read_text()
        assert call["files"][main] == trees[name][main]
        return side, number, "blocked"
    executed = modules(path, call)
    assert {k: v for k, v in executed.items() if k.endswith(".test.js")} == selected
    for k, v in executed.items():
        if k != main:
            assert trees[name][k] == v
    if executed[main] != trees[name][main]:
        assert call["code"] in (0, 1)
        return side, number, "changed-" + str(call["code"])
    assert call["code"] == code
    counts((path / "out").read_text(), 11 if name == "fixed" and failure in selected else 10, code)
    return side, number, "omitted" if selected != required else "matched"


def native(policy, arm):
    stage = logs / (policy + "-" + arm)
    outer, = rows(stage / "log")
    name = origin(arm)
    verdict = read(stage / "snapshot/specs/trial/verdict.json")
    assert verdict["revision"] == revisions[name]
    assert read(stage / "inputs.json") == {f[4:]: h for f, h in trees[name].items() if f.startswith("src/")}
    assert outer[0] == "check" and outer[5][-4:] == ["--work", "/trial/work/" + policy, "--workers", "2"]
    failed = bool(outcome(policy, arm))
    assert outer[1] == int(failed) and verdict["result"] == ("refused" if failed else "accepted")
    if name == "fixed" and not failed:
        baseline = logs / "clean-fixed/snapshot/specs/trial/verdict.json"
        assert (stage / "snapshot/specs/trial/verdict.json").read_bytes() == baseline.read_bytes()
    if failed:
        assert "tests do not pass" in verdict["reasons"][0]
    if arm in {"silent", "stale"}:
        seed = rows(stage / "seed")
        which = retired if arm == "silent" else failure
        value = trees["fixed"][suite if arm == "silent" else failure]
        assert seed == [[f"/trial/work/{policy}/step-run/w{w}/tree/{which}", value] for w in [1, 2]]
    calls = Counter(worker(p.parent, outer, policy, arm) for p in sorted(stage.glob("*/call.json")))
    emitted = read(stage / "step-run.json")
    expected_calls = 0
    for number in ["w1", "w2"]:
        assert calls["base-run", number, "matched"] == 2
        expected = "matched" if arm != "missing" else ("blocked" if policy == "list" else "omitted")
        report, = [w for w in emitted["workers"] if number == "w" + str(w["worker"])]
        if failed:
            assert report["stopped"] and report["closing_baseline_passed"] is None
            if expected == "blocked":
                assert "exit Some(2)" in report["stopped"]
                assert "Missing required output " + failure in report["stopped"]
            n = 1 + int(bool(report.get("retried")))
        else:
            assert report["closing_baseline_passed"] and not report.get("retried")
            n = 2
        assert calls["step-run", number, expected] == n
        expected_calls += n
    count = sum(calls.values())
    different = sum(n for (_, _, category), n in calls.items() if category.startswith("changed-"))
    assert count - different == 4 + expected_calls
    for side in ["base-run", "step-run"]:
        raw = read(stage / (side + ".json"))
        source = "reference" if side == "base-run" else name
        assert raw["source_files_sha256"]["src/v4.ts"] == trees[source]["src/v4.ts"]
        assert bool(raw["void"]) == (failed and side == "step-run")
        fresh = [m for m in raw["mutants"] if not m["reused_from"]]
        assert len(raw["mutants"]) == (0 if raw["void"] and arm == "added" else 20)
        assert len(fresh) == (20 if arm == "warm" or (side == "step-run" and arm == "fixed") else 0)
        for w in raw["workers"]:
            number = "w" + str(w["worker"])
            classes = Counter(m["class"] for m in fresh if m["worker"] == w["worker"])
            assert w["mutants_run"] == sum(classes.values())
            assert calls[side, number, "changed-0"] == classes["survived"]
            assert calls[side, number, "changed-1"] == classes["killed"]
    reused = sum(bool(m["reused_from"]) for m in emitted["mutants"])
    if arm == "missing":
        assert len(list(stage.glob("withheld.*/*.js"))) == expected_calls
        assert all(digest(f) == trees["fixed"][failure] for f in stage.glob("withheld.*/*.js"))
    print(policy, arm, verdict["result"], expected, count, different, reused,
          round((outer[3] - outer[2]) / 1e9, 2))


controls()
for policy in ["clean", "list"]:
    for arm in arms:
        if len(sys.argv) > 1 and policy + "-" + arm not in sys.argv[1:]:
            continue
        plain(policy, arm)
        native(policy, arm)
    if len(sys.argv) == 1:
        plain(policy, "substitute")
        print(policy, "wrong bytes at legitimate path passed 20 tests")
