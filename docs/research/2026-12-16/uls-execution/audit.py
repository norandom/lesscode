"""Check the replay from raw records without rerunning the application."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import uuid

assert __debug__
logs = Path("logs")
main = "dist/src/v4.js"
suite = "dist/src/test/v4.test.js"
retired = "dist/src/test/retired.test.js"
failure = "dist/src/test/failure.test.js"
handler = "dist/esm/uuid-bin.js"
entry = "dist/esm/bin/uuid"
sides = {"base-run": "reference", "step-run": "candidate"}
expected = {"clean": 0, "silent": 0, "stale": 1, "reset": 0}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def lines(path):
    return [json.loads(row) for row in path.read_bytes().splitlines()]


def emit(tree):
    return {str(p.relative_to(tree)): sha(p) for p in (tree / "dist").rglob("*") if p.is_file()}


def observe(path, outer):
    call = read(path / "call.json")
    assert str(call["start"]) == path.name and call["stage"] == path.parent.name
    assert outer[2] <= call["start"] < call["end"] <= outer[3] and call["stable"]
    files = call["files"]
    prefix = "file://" + call["cwd"] + "/"
    loaded, executed = {}, set()
    for pid, event, *args in lines(path / "load.jsonl"):
        if event != "load":
            continue
        name, digest = args
        assert name.startswith("dist/") and files[name] == digest and (pid, name) not in loaded
        loaded[pid, name] = digest
    covered = set()
    for report in (path / "v8").glob("coverage-*.json"):
        _, pid, stamp, _ = report.name.split("-")
        assert call["start"] // 1000000 <= int(stamp) <= call["end"] // 1000000
        covered.add(int(pid))
        for script in read(report)["result"]:
            if not script["url"].startswith(prefix):
                continue
            name = script["url"][len(prefix):]
            top = script["functions"][0]["ranges"][0]
            if top["startOffset"] == 0 and top["count"] > 0:
                executed.add((int(pid), name))
    assert loaded and {pid for pid, _ in loaded} <= covered, (path, "missing coverage")
    if call["cwd"] == "/trial/arms/missing":
        assert [name for pid, name in loaded] == [entry] and not executed
    else:
        assert executed == set(loaded), (path, executed ^ set(loaded))
    return call, {name: loaded[pid, name] for pid, name in executed}


def counts(out, passed, failed):
    assert f"pass {passed}\n" in out and f"fail {failed}\n" in out


def controls():
    direct = logs / "direct"
    statuses = {row[0]: row[1] for row in lines(direct / "log")}
    assert len(statuses) == 10 and {k: v for k, v in statuses.items() if v} == {"stale": 1}
    for arm, status in expected.items():
        counts((direct / (arm + ".out")).read_text(), 20 if arm == "silent" else 10, status)
    assert sha(Path("protected") / failure) == "397872ef3828ed98f9befae52fb42f7cfadd7b497526a0b73bd8445187100dee"
    assert sha(Path("candidate/src/v4.ts")) == sha(Path("frozen/ts/fault"))
    assert sha(Path("reference/src/v4.ts")) == sha(Path("frozen/ts/base/src/v4.ts"))
    assert sha(Path("protected/src/test/failure.test.ts")) == sha(Path("frozen/ts/regression"))


def verdict(stage):
    return logs / stage / "snapshot/specs/trial/verdict.json"


def identity(receipt):
    return tuple(receipt[key] for key in ("config_sha256", "test_files_sha256",
                                           "source_files_sha256", "pack_sha256"))


def steps():
    original = read(Path("receipts/ts/native/clean/step-run.json"))
    assert identity(original) == identity(read(Path("receipts/ts/native/unprotected/step-run.json")))
    for stage, status in expected.items():
        folder = logs / stage
        outer, = lines(folder / "log")
        assert outer[0:2] == ["check", status] and outer[5][1:3] == ["step", "check"]
        decision = read(verdict(stage))
        assert decision["revision"] == "7cba1bf009629baa5f238beafb99e5412377fad4"
        assert decision["result"] == ("refused" if status else "accepted")
        assert decision["hashes"] == read(verdict("clean"))["hashes"]
        if not status:
            assert sha(verdict(stage)) == sha(verdict("clean"))
        for side, source in sides.items():
            raw = read(folder / (side + ".json"))
            assert identity(raw) == identity(read(logs / "clean" / (side + ".json")))
            if side == "step-run":
                assert identity(raw) == identity(original)
            if side != "step-run" or not status:
                assert raw["counts_by_class"] == {"killed": 13, "survived": 3, "invalid": 4}
                reused = sum(bool(m["reused_from"]) for m in raw["mutants"])
                assert reused == (0 if stage == "clean" else 20)
            else:
                assert raw["void"] and len(raw["mutants"]) == 20
                assert all(m["reused_from"] for m in raw["mutants"])
                assert all(w["mutants_run"] == 0 for w in raw["workers"])
            for worker in ["w1", "w2"]:
                path = folder / (side + "-" + worker + ".json")
                assert sha(path) == sha(logs / "clean" / (side + "-w1.json"))
                assert not any(name.startswith("dist/") for name in read(path))
                assert read(path)["src/v4.ts"] == sha(Path(source) / "src/v4.ts")

        launches = Counter()
        mutations = 0
        for path in sorted(folder.glob("*/call.json")):
            call, executed = observe(path.parent, outer)
            tree = Path(call["cwd"])
            side, worker = tree.parts[-3:-1]
            assert str(tree) == f"/trial/session/ts/work/{side}/{worker}/tree"
            assert call["argv"] == ["/bin/sh", "/trial/old.sh", "ts", "tests"]
            files = emit(Path(sides[side]))
            selected = {suite: files[suite]}
            if side == "step-run" and stage == "silent":
                selected[retired] = files[suite]
            if side == "step-run" and stage == "stale":
                selected[failure] = sha(Path("protected") / failure)
            if side == "step-run":
                candidate_tests = sorted(selected)
            assert {k: v for k, v in executed.items() if k.endswith(".test.js")} == selected
            if executed[main] != files[main]:
                assert stage == "clean"
                mutations += 1
                continue
            assert call["files"] == {**files, **selected}
            launches[side, worker] += 1
            assert call["code"] == int(failure in selected)
            counts((path.parent / "out").read_text(), 20 if retired in selected else 10, call["code"])
        assert launches == Counter({(s, w): 2 for s in sides for w in ["w1", "w2"]})
        assert mutations == (32 if stage == "clean" else 0)
        print(stage, decision["result"], sum(launches.values()), "unchanged emits,",
              mutations, "different v4 emits,", candidate_tests)


def modules():
    folder = logs / "modules"
    rows = lines(folder / "log")
    assert len(rows) == 16
    observed = sorted(folder.glob("*/call.json"))
    assert len(observed) == 8
    original = emit(Path("arms/base"))
    verified = {}
    for i, arm in enumerate(["base", "changed", "missing", "repair"]):
        source = Path("arms", arm)
        files = emit(source)
        if arm == "changed":
            assert (source / handler).read_bytes() == (Path("arms/base") / handler).read_bytes() + b"\n"
            assert {k for k in files if files[k] != original[k]} == {handler}
        elif arm == "missing":
            assert handler not in files and files[handler + ".withheld"] == original[handler]
        else:
            assert files == original
        code = int(arm == "missing")
        response = b"" if code else (str(uuid.uuid5(uuid.NAMESPACE_DNS, "example.com")) + "\n").encode()
        command = ["/trial/tools/node", entry, "v5", "example.com", "DNS"]
        for n in range(2):
            idx = 2 * i + n
            pair = rows[2 * idx:2 * idx + 2]
            for label, rc, _, _, cwd, args in pair:
                assert cwd == "/trial/arms/" + arm and rc == code
                assert args == (["python3", "/kit/watch.py"] if label.endswith("-seen") else []) + command
                assert (folder / (label + ".out")).read_bytes() == response
                err = (folder / (label + ".err")).read_bytes()
                assert b"ERR_MODULE_NOT_FOUND" in err and b"uuid-bin.js" in err if code else not err
            path = observed[idx].parent
            call, executed = observe(path, pair[1])
            assert call["cwd"] == cwd and call["argv"] == command and call["code"] == code
            assert call["files"] == files and (path / "out").read_bytes() == response
            if code:
                assert not executed
            else:
                assert len(executed) == 18 and executed[handler] == files[handler]
                assert executed[entry] == original[entry]
            assert verified.setdefault(arm, executed) == executed
        print(arm, "exit", code, len(executed), "covered modules", executed.get(handler, "unresolved"))
    assert verified["base"] == verified["repair"]
    assert verified["changed"].keys() == verified["base"].keys()


controls()
steps()
modules()
