"""Run in the unpacked results directory. No project execution."""
import hashlib
import json
from pathlib import Path


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


oracle = read(Path("oracle.json"))
seen = set()
controls = 0
elapsed = []
ends = []
for lang in ["py", "js"]:
    roots = list(Path("raw").glob(lang + "-*"))
    assert len(roots) == 9
    for label in "original reference equal unknown missing alternative fault retry repair".split():
        d, = [p for p in roots if p.name.split("-")[1] == label]
        r = read(d/"receipt.json")
        run = read(d/"run.json")
        config = read(d/"config.json")
        elapsed.append(run["end"] - run["start"])
        ends.append(run["end"])
        assert 0 < elapsed[-1] <= 180
        failed = label in {"alternative", "fault", "retry"}
        partial = label in {"missing", "unknown"}
        assert run["status"] == (3 if failed else 2 if partial else 0)
        if failed:
            assert r["void"] and r["review"]["unexecuted"] == [1]
        else:
            assert not r["void"] and r["incomplete"] == partial
            assert r["counts_by_class"] == {"killed": 1}
        w = r["review"]["worker"]
        s = w["selection"]
        assert not w["publication"] and s["ticket"] == d.name
        assert s["tool_identities"] == oracle["tools"]
        assert s["snapshot"] == config["expect_snapshot"]
        expected = oracle[lang][int(label != "original")]
        assert s["expected"] == expected
        defs = s["definitions"]
        assert len({p["path"] for p in defs}) == len(defs) == 2
        alt = int(label == "alternative")
        assert s["choice"] == (None if label == "unknown" else alt)
        assert config["files"] == [defs[alt]["path"]]
        if label == "unknown":
            assert "ALTERNATE" not in config["env"] and "unknown dispatch" in w["gap"]
        elif label == "missing":
            assert "state" in w["gap"] and not w["invocations"]
        else:
            assert w["gap"] == ("observed difference" if failed else None)
        files = sorted(d.glob("*.events"), key=lambda f: read(f.with_suffix(".json"))["start"])
        assert len(files) == (2 if failed else 3)
        if label != "missing":
            assert len(files) == len(w["invocations"])
            assert w["invocations"][0]["controls"] == ["namesake", "stale", "mixed", "reordered"]
            controls += len(w["invocations"][0]["controls"])
        end = run["start"]
        for i, f in enumerate(files):
            m = read(f.with_suffix(".json"))
            assert end <= m["start"] < m["end"] <= run["end"]
            end = m["end"]
            assert end - m["start"] <= 90 and m["ticket"] == d.name
            assert f.stem == m["attempt"] and f.stem not in seen
            seen.add(f.stem)
            mutant = i == 1 and not failed
            assert m["status"] == int(mutant or failed)
            data = [json.loads(line) for line in f.read_bytes().splitlines()]
            assert {a["attempt"] for a in data} == {f.stem}
            states = [a["state"] for a in data if a["kind"] == "state"]
            target = defs[alt]["path"]
            sha = r["review"]["planned"][0]["sha256"] if mutant else defs[alt]["digest"]
            assert m["files"][target] == sha and m["files"][s["test"]] == expected["test"]
            if lang == "py":
                assert data[0]["worker"].startswith("gw")
                assert {tuple(a["source"]) for a in data if a["kind"] == "call"} == {(target, sha)}
            else:
                loaded = {a["script"]: (a["file"], a["sha"]) for a in data if a["kind"] == "loaded"}
                assert {loaded[a["script"]] for a in data if a["kind"] == "state"} == {(target, sha)}
            if label == "missing":
                if not mutant:
                    assert states == expected["states"][1:]
                continue
            inv = w["invocations"][i]
            assert inv["attempt"] == f.stem and inv["mutated"] == mutant
            assert inv["loaded"] == [target, sha] and inv["states"] == states
            assert inv["log_sha256"] == digest(f.with_suffix(".log"))
            assert inv["events_sha256"] == digest(f)
            assert inv["matches_reference"] == (not failed and not mutant)
            if not mutant:
                assert inv["calls"] == expected["callers"]
                assert (states != expected["states"]) == failed
                if failed:
                    assert (b"AssertionError" if lang == "py" else b"undefined occupancy") in f.with_suffix(".log").read_bytes()
                    if lang == "py":
                        assert states[-1][:2] != expected["states"][-1][:2]
                    else:
                        assert states[-1][0] is False and expected["states"][-1][0] is True

assert len(seen) == 48 and controls == 64
print(len(elapsed), "runs,", len(seen), "invocations,", controls, "adverse controls")
print("max seconds", max(elapsed), "final epoch", max(ends))
