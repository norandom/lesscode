"""Verify the frozen SG58 plans and verdicts against SG57. See R292 for layout."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess as sp
from tempfile import TemporaryDirectory

if not __debug__:
    raise RuntimeError("Enable assertions for the archive audit")

old, out = Path("old"), Path("out")
color = "src/color.rs"


def read(path):
    return json.loads(path.read_bytes())


def digest(data):
    return sha256(data).hexdigest()


def manifest(path):
    return {str(Path(name)): value for value, name in
            (line.split("  ", 1) for line in path.read_text().splitlines())}


def apply(source, patch):
    with TemporaryDirectory() as work:
        path = Path(work, color)
        path.parent.mkdir()
        path.write_bytes(source)
        sp.run(["git", "apply", "--no-index", patch.resolve()], cwd=work, check=True)
        return path.read_bytes()


def complete(run, count, source):
    assert run["pack_sha256"] == read(old / "base-run.json")["pack_sha256"]
    assert run["annotation_decisions"] is None and not run["invalid_before_run"]
    assert not run["incomplete"] and run["void"] is None
    assert run["source_files_sha256"][color] == digest(source)
    assert run["counts_by_class"] == {"killed": count}
    assert len(run["mutants"]) == count
    worker, = run["workers"]
    assert worker["closing_baseline_passed"] and worker["mutants_run"] == count
    for m in run["mutants"]:
        assert m["class"] == "killed" and m["exit_code"] == 100
        assert m["reused_from"] is None
    return [m["sha256"] for m in run["mutants"]]


original = (old / "base.rs").read_bytes()
edited = (old / "edit.rs").read_bytes()
tests = read(old / "plan-run.json")["test_files_sha256"]
pinned = read(old / "base-run.json")["test_files_sha256"]
assert tests != pinned
files = manifest(old / "source.sha256")
assert manifest(out / "base.files") == files
assert manifest(out / "edit.files") == {**files, color: digest(edited)}
for side, name, source, count in (("base", "base", original, 15), ("edit", "step", edited, 19)):
    config = read(old / f"{name}-config.json")
    assert read(out / f"{side}.json") == dict(config, source_root=f"/trial/{side}")
    plan = read(out / f"{side}-plan.json")
    assert not plan["incomplete"] and sum(f["noticed"] for f in plan["functions"]) == count
    run = read(out / f"{side}-run.json")
    assert run["test_files_sha256"] == tests
    hashes = complete(run, count, source)
    assert hashes == [m["sha256"] for m in read(old / f"{name}-run.json")["mutants"]]
    for fault in ("code", "red"):
        target = digest(apply(source, old / f"{side}-{fault}.patch"))
        assert target not in hashes
        print(side, fault, target, "absent")

cases = {"clean": None, "code": ("BrightCyan", "95", "96"),
         "red": ("TrueColor { r: 103, g: 0, b: 0 }", "30", "31")}
for suite, base, test_hash in (("original", "67d9f75", tests), ("protected", "80daffd", pinned)):
    for fault, witness in cases.items():
        folder = out / f"{suite}-{fault}"
        target = apply(edited, old / f"edit-{fault}.patch") if witness else edited
        assert apply(original, folder / "change.patch") == target
        verdict = read(folder / "verdict.json")
        assert verdict["base"].startswith(base)
        assert verdict["revision"] == (folder / "revision").read_text().strip()
        assert read(folder / "step.json") == dict(read(old / "step.json"), base=verdict["base"])
        blob = sp.check_output(["git", "hash-object", "--stdin"], input=target)
        assert blob.decode().strip() == verdict["hashes"]["scope"][color]
        before, after = (read(folder / f"{arm}-run.json") for arm in ("base", "step"))
        assert before["test_files_sha256"] == after["test_files_sha256"] == test_hash
        assert after["source_files_sha256"][color] == digest(target)
        for arm in ("base", "step"):
            config = read(folder / f"{arm}-config.json")
            expected_config = read(old / f"{arm}-config.json")
            assert config == dict(expected_config, source_root=config["source_root"])
        complete(before, 15, original)
        checks = verdict["checks"]
        rejected = suite == "protected" and fault != "clean"
        assert int((folder / "exit").read_text()) == int(rejected)
        assert verdict["result"] == ("refused" if rejected else "accepted")
        if rejected:
            assert checks[-1]["name"] == "tests and fault runs"
            assert checks[-1]["result"] == "refused" and after["void"]
            logs = list(folder.glob("first-run-*.log"))
            assert len(logs) == 2 and after["workers"][0]["mutants_run"] == 0
            label, wrong, expected = witness
            for log in logs:
                text = log.read_text()
                assert "155 passed, 1 failed, 0 skipped" in text
                assert "panicked at tests/palette.rs" in text and label in text
                assert f'left: "{wrong}"' in text and f'right: "{expected}"' in text
        else:
            assert len(checks) == 7 and all(c["result"] == "pass" for c in checks)
            complete(after, 19, target)
        print(folder.name, verdict["revision"][:7], verdict["result"])
