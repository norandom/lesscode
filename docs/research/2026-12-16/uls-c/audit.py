"""Offline cross-checks of the archived transcripts against earlier observations."""
import json
from pathlib import Path
import hashlib
import subprocess
import sys
import tempfile


def log_for(folder):
    events = [json.loads(line) for line in (folder / "log").read_text().splitlines()]
    assert len({row[0] for row in events}) == len(events)
    assert all(start < end and Path(cwd).is_absolute() and args
               for _, start, end, _, cwd, args in events)
    return {row[0]: row[3] for row in events}


def direct(lang, folder, codes):
    changed, error, state, failure, count = {
        "py": ([3, 6], "BadSignature", "cursor 0", "assert 0 == 3", "41 passed"),
        "ts": ([4, 7], "RangeError", "after 0 0", "actual: [ 0, 0 ]", "pass 10"),
        "js": ([4, 7], "TypeError", "after 0 0", "actual: [ 0, 0 ]", "pass 5"),
        "java": ([4], "java.io.IOException", "after position 4", "expected: <5> but was: <4>",
                 "33 tests successful"),
        "rs": ([6], "Err(DataTooLong)", "after 0 []", "overflow_keeps_indicator", "49 passed"),
    }[lang]
    ref = Path("results", lang + "-base-arms-sample", "out").read_bytes()
    for arm in ["base", "equivalent", "fault", "protected", "caught", "repair"]:
        if lang in ("ts", "java"):
            assert codes[arm + "-build"] == 0
        assert codes[arm + "-tests"] == (0 if arm != "caught" else 100 if lang == "rs" else 1)
        log = (folder / (arm + "-tests." + ("err" if lang == "rs" else "out"))).read_text()
        if arm == "caught":
            assert failure in log
        if arm in {"base", "equivalent", "fault"}:
            assert count in log
        if arm not in {"caught", "protected"}:
            assert codes[arm + "-oracle"] == 0
            actual = (folder / (arm + "-oracle.out")).read_bytes()
            if arm != "fault":
                assert actual == ref
                continue
            lines = actual.decode().splitlines()
            before = ref.decode().splitlines()
            assert [i for i, (a, b) in enumerate(zip(lines, before, strict=True), 1) if a != b] == changed
            assert lines[changed[-1] - 2].startswith(error)
            assert lines[changed[-1] - 1].startswith(state)
    print(lang, count, "changed lines", changed, "caught and restored")


def read(path):
    return json.loads(path.read_text())


def verify_history(folder, spec, stage):
    root = Path("frozen", folder.name)
    commits = [line.split(" ", 2)[1:] for line in (folder / "history").read_text().splitlines()
               if line.startswith(stage + " ")]
    with tempfile.TemporaryDirectory() as repo:
        def git(*args):
            return subprocess.check_output(["git", "-C", repo, *args])
        git("init", "-q")
        git("fetch", "-q", str((folder / (stage + ".bundle")).resolve()), "main")
        assert git("rev-list", "--reverse", "FETCH_HEAD").decode().splitlines() == [c for c, _ in commits]
        sample = root / "base" / spec["site"]
        for commit, label in commits:
            if label == "omit effect":
                sample = root / "fault"
            if label == "restore exact source":
                sample = root / "base" / spec["site"]
            if label == "stale source":
                sample = root / "equivalent"
            assert git("show", commit + ":" + spec["site"]) == sample.read_bytes()
            if label == "regression":
                assert git("show", commit + ":" + spec["regression"]) == (root / "regression").read_bytes()
            if label == "record evidence":
                assert stage == "guarded" and sample == root / "base" / spec["site"]
        if stage == "unprotected":
            assert commits[-1][1] == "omit effect"
            assert not git("ls-tree", "FETCH_HEAD", "--", spec["regression"])


def ordinary(folder, codes):
    lang = folder.name
    spec = read(Path("frozen", lang, "spec.json"))
    for stage in ["stage", "unprotected", "guarded"]:
        verify_history(folder, spec, stage)
    if lang == "js":
        for key in ["plan", "unprotected", "guarded"]:
            assert codes[key] == 3 and "not supported: javascript" in (folder / (key + ".err")).read_text()
        print(lang, "unsupported")
        return
    assert codes["begin"] == codes["plan"] == 0
    plan = read(folder / "plan-run.json")
    assert not plan["incomplete"]
    assert codes["result"] == 2 and "no committed verdict" in (folder / "result.out").read_text()
    report = read(folder / "finish.json")
    verdict = (folder / "committed/specs/trial/verdict.json").read_bytes()
    assert verdict == (folder / "protection/specs/trial/verdict.json").read_bytes()
    assert hashlib.sha256(verdict).hexdigest() == report["verdict_sha256"]
    waiting = report["functions"][0]["waiting"]
    expected = {"py": (1, 0, 0, 0), "ts": (13, 3, 4, 3),
                "java": (2, 21, 1, 20), "rs": (2, 1, 0, 1)}
    counts = plan["counts_by_class"]
    assert (counts.get("killed"), counts.get("survived", 0),
            counts.get("timeout", 0) + counts.get("invalid", 0), waiting) == expected[lang]
    assert codes["protection"] == 0
    assert codes["finish"] == int(waiting > 0)
    if plan["counts_by_class"].get("survived"):
        assert codes["pin"] == 1 and read(folder / "pin.json")["result"] == "rejected"
    print(lang, plan["counts_by_class"], "waiting", waiting)
    def verdict(key):
        return read(folder / key / "specs/trial/verdict.json")

    def run(key):
        return read(folder / "native" / key / "step-run.json")

    first = "clean" if lang == "ts" else "unprotected"
    if lang == "ts":
        assert codes["unprotected"] == 1
        assert verdict(first)["revision"] == verdict("unprotected")["revision"]
        for field in ["config_sha256", "test_files_sha256", "source_files_sha256"]:
            assert run(first)[field] == run("unprotected")[field]
        assert "failure.test.js" not in (folder / "contamination/clean-files").read_text()
        assert "failure.test.js" in (folder / "contamination/first-run-w1-1.log").read_text()
    if lang in {"py", "ts"}:
        assert codes[first] == 0 and verdict(first)["result"] == "accepted"
        row = verdict(first)["functions"][0]
        assert row["before"] == row["after"]
        assert row["before"]["unnoticed"] == expected[lang][1]
    if lang == "rs":
        assert codes[first] == 1 and "rise from 1 to 2" in verdict(first)["reasons"][0]
    if lang == "java":
        assert codes[first] == 124 and verdict(first)["result"] == "not_judged"
        base = read(folder / "native/unprotected/base-run.json")
        assert base["counts_by_class"] == {"killed": 7, "survived": 104}
        assert all("stopped from outside" in w["stopped"] for w in base["workers"])
        assert sum(map(len, verdict(first)["functions_run"].values())) == 12
        full = read(folder / "native/guarded/base-run.json")
        assert len(full["mutants"]) == 282
        assert sum(bool(m["reused_from"]) for m in full["mutants"]) == 111
        assert all(w["closing_baseline_passed"] for w in full["workers"])
    print(lang, "without regression", codes[first], "with regression", codes["guarded"])
    for key in ["guarded", "repeat"]:
        assert codes[key] == 1 and verdict(key)["result"] == "refused"
        assert "tests do not pass on the step" in verdict(key)["reasons"][0]
        assert verdict(key)["revision"] == verdict("guarded")["revision"]
        symptom = {"py": "assert 0 == 3", "ts": "actual: [ 0, 0 ]",
                   "rs": "overflow_keeps_indicator", "java": "1 tests failed"}
        assert any(symptom[lang] in (w["stopped"] or "") for w in run(key)["workers"])
    assert codes["restored"] == codes["record"] == codes["guard"] == 0
    restored = verdict("restored")
    ledger = read(folder / "recorded/ledger.jsonl")
    assert ledger["result"] == restored["result"] == "accepted"
    assert ledger["hashes"] == restored["hashes"]
    assert restored["hashes"]["tests"] == verdict("guarded")["hashes"]["tests"]
    assert restored["base"] == verdict("guarded")["base"]
    for key in ["stale-record", "stale-guard"]:
        assert codes[key] == 1 and "changed after the verdict" in (folder / (key + ".out")).read_text()
    print(lang, "two refusals, restoration, record, guard, two stale refusals")


assert __debug__
total = 0
for name in ["py", "ts", "js", "java", "rs"]:
    path = Path("receipts", name)
    codes = log_for(path)
    direct(name, path, codes)
    total += len(codes)
    if sys.argv[1:] != ["direct"]:
        ordinary(path, codes)
print(total, "commands")
