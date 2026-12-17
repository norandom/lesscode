"""Check the evidence without running the specimen or changing any verdict."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from project import project

if not __debug__:
    raise RuntimeError("Enable assertions")
logs = Path("logs")
site = "src/itsdangerous/serializer.py"
cases = ["original", "equivalent", "fault", "protected", "repair"]
commands = [json.loads(line) for line in (logs / "commands").read_bytes().splitlines()]


def read(path):
    return json.loads((logs / path).read_bytes())


def cmd(key, expected, limit):
    row, = [r for r in commands if r[0] == key]
    assert row[1] == expected and 0 < row[3] - row[2] <= limit * 10**9
    return (logs / (key + ".out")).read_text()


def observations():
    outputs = {}
    for case in cases:
        bad = case in {"fault", "protected"}
        suite = cmd(case + "-tests", int(case == "protected"), 90)
        passed = 42 if case == "repair" else 41
        assert f"{passed} passed" in suite and "bringing up nodes" in suite
        if case == "protected":
            assert "1 failed" in suite and "assert 0 == 3" in suite
        plain = cmd(case + "-plain", 0, 30)
        assert plain == cmd(case + "-trace", 0, 30)
        data = project(plain.splitlines())
        outputs[case] = data
        assert [x["start"] for x in data] == [0, 0, 0]
        assert [x["size"] for x in data] == [29, 3, 3]
        assert [x["result"] for x in data] == ["return 7", "BadSignature No b'.' found in value", "return 7"]
        end = [x["cursor"] for x in data]
        assert end == ([0, 0, 0] if bad else [29, 3, 3])
        trace = (logs / (case + "-trace.err")).read_text().splitlines()
        assert [s for s in trace if " unsign " in s] == [
            f"signer.py 244 unsign {end[0]}", f"signer.py 244 unsign {end[1]}", f"observe.py 11 unsign {end[2]}"]
        assert all(s.startswith("encoding.py 11 ") for s in trace if " want_bytes " in s)
        print(case, passed, "passes", "cursor", *end)
    original = (logs / "original-plain.out").read_text().splitlines()
    withheld = (logs / "withheld.txt").read_text().splitlines()
    assert withheld == original[:5] + original[6:]
    partial = project(withheld)
    assert partial[1]["cursor"] is None
    for case in ["original", "fault"]:
        finding = ["gap" if a["cursor"] is None else "equal" if a == b else "different"
                   for a, b in zip(partial, outputs[case], strict=True)]
        assert finding == (["equal", "gap", "equal"] if case == "original" else ["different", "gap", "different"])
        print("withheld vs", case, *finding)


def structural():
    first, second = [json.loads(cmd("discover-" + name, 0, 60)) for name in ["load", "loads"]]
    assert first["snapshot"] == second["snapshot"]
    for row in [first, second]:
        assert row["review_required"] and not row["complete"] and row["visited"] == 9
    assert {r["call"]["spelling"] for r in first["calls"]["outgoing"] if not r["target"]} == {"self.loads", "f.read"}
    assert any(r["call"]["owner"] == "TestSerializer.test_file" and r["target"] is None
               for r in first["calls"]["alternatives"])
    targets = {r["call"]["spelling"]: r["target"] for r in second["calls"]["outgoing"]}
    assert targets["want_bytes"]["file"] == "src/itsdangerous/encoding.py" and targets["signer.unsign"] is None
    assert cmd("scope-original", 0, 60) == cmd("scope-fault", 0, 60)
    scope = read("scope-original.out")
    assert len(scope["files"]) == 10 and len(scope["edges"]) == 185
    for name, count in [("want_bytes", 2), ("unsign", 4)]:
        leads = [r[2] for r in scope["edges"] if r[:2] == [site, "loads"] and r[3] == name]
        assert len(leads) == count
        print(name, *leads)
    writes = [json.loads(cmd("analyse-" + name, 0, 60))["write_sites"] for name in ["original", "fault"]]
    assert writes[0] == writes[1] and len(writes[0]) == 35 and site + ":349" not in writes[0]
    print("unchanged scope edges", len(scope["edges"]), "unchanged write sites", len(writes[0]))


observations()
structural()


def sha(data):
    return sha256(data).hexdigest()


def bundle(case):
    heads = read("heads.json")
    with tempfile.TemporaryDirectory(dir=".") as scratch:
        def git(*args):
            return subprocess.check_output(["git", *args], cwd=scratch)

        git("init", "-qb", "main")
        git("fetch", "-q", str((logs / (case + ".bundle")).resolve()), "main")
        assert git("rev-parse", "FETCH_HEAD").decode().strip() == heads[case]
        declaration = json.loads(git("show", "FETCH_HEAD:.kiro/specs/trial/step.json"))
        base = declaration["base"]
        git("merge-base", "--is-ancestor", base, "FETCH_HEAD")
        source = Path("frozen/py/base")
        assert sorted(declaration["scope"]) == sorted(str(p.relative_to(source)) for p in source.glob("src/**/*.py"))
        for path in source.rglob("*"):
            if not path.is_file():
                continue
            rel = str(path.relative_to(source))
            assert git("show", base + ":" + rel) == path.read_bytes()
            expected = path
            if rel == site:
                if case in {"fault", "protected"}:
                    expected = Path("frozen/py/fault")
                elif case == "equivalent":
                    expected = Path("frozen/py/equivalent")
            assert git("show", "FETCH_HEAD:" + rel) == expected.read_bytes()
        if case in {"protected", "repair"}:
            assert git("show", "FETCH_HEAD:tests/test_cursor.py") == Path("frozen/py/regression").read_bytes()
        if case == "review":
            assert git("show", base + ":review/observe.py") == Path("cases/py/src/observe.py").read_bytes()
            assert git("show", base + ":review/project.py") == Path("/study/project.py").read_bytes()
        return declaration, sha(git("show", "FETCH_HEAD:" + site))


def ordinary(case):
    failed = case == "protected"
    cmd("check-" + case, int(failed), 240)
    declaration, digest = bundle(case)
    path = Path(case)
    verdict = read(path / "specs/trial/verdict.json")
    assert verdict["revision"] == read("heads.json")[case] and verdict["base"] == declaration["base"]
    assert verdict["result"] == ("refused" if failed else "accepted")
    assert not declaration.get("frame_spec") and not declaration.get("observer")
    assert not {"observations", "effects", "pairs", "obligation"}.intersection(verdict)
    for side in ["base", "step"]:
        run = read(path / (side + "-run.json"))
        wanted = digest if side == "step" else sha(Path("frozen/py/base", site).read_bytes())
        assert run["source_files_sha256"][site] == wanted
        assert len(run["workers"]) == 2
        if failed and side == "step":
            assert run["void"] and not run["mutants"]
            assert all("assert 0 == 3" in w["stopped"] for w in run["workers"])
        else:
            assert not run["void"] and all(w["closing_baseline_passed"] for w in run["workers"])
            mutation, = run["mutants"]
            assert mutation["class"] == "killed" and not mutation["reused_from"]
            assert sum(w["mutants_run"] for w in run["workers"]) == 1
    print(case, verdict["result"], "fresh candidate kills", len(run["mutants"]))
for case in cases: ordinary(case)


def boundary():
    review = Path("review-work")
    obligation = json.loads((review / "obligation.json").read_bytes())
    raw = (review / "baseline.json").read_bytes()
    base = json.loads(raw)
    declaration, _ = bundle("review")
    assert base["base"] == declaration["base"]
    assert base["step_commit"] == read("heads.json")["review"]
    assert base["review"]["observer"] == declaration["observer"] == "python-cursor-study"
    assert sha(raw) == obligation["baseline_sha256"]
    assert len(base["inputs"]) == 13
    for name, entry in base["inputs"].items():
        assert sha((review / "source" / name).read_bytes()) == entry["sha256"]
    assert base["run"]["functions"] == {site: ["load"]}
    check = read("original/step-config.json")["functions"]
    assert {k: v for k, v in check.items() if v} == base["run"]["functions"] and len(check) == 8
    assert obligation["required"] and obligation["effects"] is None
    assert obligation["adapter"] == "rust-trial-thresholds-v1"
    pairs = obligation["pairs"]
    assert sorted(p["location"] for p in pairs) == sorted(declaration["scope"])
    for row in pairs:
        assert row["language"] == "python" and row["coverage"] == "unsupported"
        assert row["reason"] == "outside the reviewed threshold adapter"
        assert row["observations"] == ["return or error", "stream cursor", "signer selection"]
    solver = json.loads((review / "solver/solver-version.command.json").read_bytes())
    assert solver["exit"] == 0 and solver["sha256"] == obligation["solver"]["sha256"]
    assert (review / "solver/solver-version.txt").read_text().strip() == obligation["solver"]["version"]
    print("review", obligation["adapter"], len(pairs), "unsupported, no effects, verified solver version")
    return obligation


boundary()
assert len(commands) == len(set(r[0] for r in commands)) == 27
for item in Path("frozen/py/base").rglob("*"):
    if item.is_file():
        assert item.read_bytes() == (Path("cases/py") / item.relative_to("frozen/py/base")).read_bytes()
assert Path("cases/py/src/observe.py").is_file()
assert all(line.startswith("encoding.py 11 ") for line in
           (logs / "original-trace.err").read_text().splitlines() if " want_bytes " in line)
assert "encoding.py 11 want_bytes" in (logs / "original-trace.err").read_text()
row, = [r for r in commands if r[0] == "review-plan"]
assert row[1] == 124 and 240 <= (row[3] - row[2]) / 1e9 < 251
assert not (logs / "plan.json").exists() and not Path("review-work/submission.json").exists()
assert (logs / "review-plan.err").read_text().count("outside the reviewed threshold adapter") == 8
run = json.loads(Path("review-work/faults/plan-run.json").read_bytes())
assert "stopped from outside" in run["void"] and "planted files were restored" in run["void"]
assert run["counts_by_class"] == {"killed": 60, "survived": 55}
assert sum(w["mutants_run"] for w in run["workers"]) == len(run["mutants"]) == 115
assert all(not m["reused_from"] for m in run["mutants"])
assert sum(m["site"]["file"] == site for m in run["mutants"]) == 1
assert all(w["closing_baseline_passed"] is None for w in run["workers"])
for worker in (1, 2):
    tree = Path(f"review-work/faults/w{worker}/tree")
    for p in Path("review-work/source/src").rglob("*.py"):
        assert (tree / p.relative_to("review-work/source")).read_bytes() == p.read_bytes()
print("review-plan timeout, void after 115 mutations, restored both worker trees, no final plan")
