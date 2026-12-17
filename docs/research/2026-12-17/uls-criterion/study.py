from fixtures import *
import hashlib
import sys
import time

core = "/trial/tools/core"
ledger = Path(".kiro/ledger.jsonl")
verdict = decl.with_name("verdict.json")
evidence = decl.with_name("evidence.json")
history = logs / "commands"
digest = lambda data: hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def invoke(label, tree, args, expected):
    started = time.time_ns()
    run = subprocess.run(["timeout", "-k", "5", "90" if "check" in args else "15", *args],
                         cwd=tree, capture_output=True)
    end = time.time_ns()
    (logs / (label + ".out")).write_bytes(run.stdout)
    (logs / (label + ".err")).write_bytes(run.stderr)
    with history.open("a") as out:
        print(json.dumps([label, str(tree), args, started, end, run.returncode]), file=out)
    print(label, run.returncode, round((end-started)*1e-9, 3), run.stdout[-230:].decode().strip(), flush=True)
    assert sum(c[4]-c[3] for c in map(json.loads, history.read_text().splitlines())) < 420_000_000_000
    if expected is not None:
        assert run.returncode == expected, run.stderr
    return run.returncode


def direct():
    copy = root / "work/reference"
    shutil.copytree(root / "cases/original", copy, ignore=shutil.ignore_patterns(".git"))
    invoke("direct", copy, command, 0)
    shutil.copyfile(copy / "cursor.json", logs / "reference.json")
    assert read(logs / "reference.json")["output"] == (prev / "original-plain.out").read_text()


def verify(arm, tree, folder):
    v = read(folder / verdict.name)
    before = read(prev / arm / "specs/trial" / verdict.name)
    assert v["base"] == before["base"] and v["functions_run"] == before["functions_run"]
    assert v["hashes"]["scope"] == before["hashes"]["scope"] and v["size"] == before["size"]
    assert v["hashes"]["declaration"] == git(tree, "rev-parse", f"HEAD:{decl}")
    for side in ("base", "step"):
        filename = side + "-run.json"
        run = read(folder / filename)
        old = read(prev / arm / filename)
        for field in ("counts_by_class", "pack_sha256", "incomplete", "source_files_sha256"):
            assert run[field] == old[field], field
        rows = lambda r: [(m["operator"], m["sha256"], m["class"]) for m in r["mutants"]]
        assert rows(run) == rows(old)
        if side == "step" and arm == "protected":
            assert run["void"] and not rows(run)
        else:
            assert run["counts_by_class"] == {"killed": 1}
    if arm == "protected":
        assert v["result"] == "refused" and v["checks"][-1]["name"] == "tests and fault runs"
        assert not (folder / evidence.name).exists() and not (folder / "cursor.json").exists()
        return
    failed = arm == "fault"
    assert v["result"] == ("refused" if failed else "accepted")
    assert all(
        c["result"] == "pass" for c in v["checks"][:-1])
    assert v["checks"][-1]["name"] == "evidence for criteria"
    e = read(folder / evidence.name)
    assert all(e[k] == v[k] for k in ("hashes", "revision", "base"))
    assert e["criteria"] == [dict(id="stream-position", command=command, exit_code=int(failed), passed=not failed)]
    obs = read(folder / "cursor.json")
    assert obs["output"] == (prev / (arm + "-plain.out")).read_text() and obs["exit"] == 0 and not obs["error"]
    paths = read(tree / decl)["scope"] + git(tree, "ls-files", "tests").splitlines() + ["pyproject.toml"]
    assert obs["files"] == {p: digest((tree / p).read_bytes()) for p in paths}


def check(arm):
    tree = root / "cases" / arm
    work = root / "work" / arm
    folder = logs / arm
    folder.mkdir()
    status = invoke("check-" + arm, tree, [core, "step", "check", "--declaration", str(decl),
                    "--work", str(work), "--workers", "2"], None)
    for path in [tree / decl, tree / verdict, tree / evidence, *work.glob("*.json"), *work.rglob("cursor.json")]:
        if path.is_file():
            assert not (folder / path.name).exists()
            shutil.copyfile(path, folder / path.name)
    assert status == int(arm in ("fault", "protected"))
    assert read(tree / verdict)["revision"] == git(tree, "rev-parse", "HEAD")
    verify(arm, tree, folder)


def publish(key):
    tree = root / "cases" / key
    expected = None if key == "substitute" else int(key != "repair")
    if key in ("stale", "substitute"):
        git(root, "clone", "-qb", "main", "cases/repair", str(tree))
        git(tree, "switch", "-C", "main", "HEAD~1")
        if key == "stale":
            with (tree / "tests/reference.txt").open("a") as out:
                print(file=out)
        else:
            shutil.copyfile(logs / "fault" / evidence.name, tree / evidence)
    commit(tree, "Commit " + key + " evidence control")
    assert not (tree / ledger).exists()
    record = [core, "step", "record", "--declaration", str(decl)]
    rc = invoke("record-" + key, tree, record, expected)
    if rc == 0:
        data = (tree / ledger).read_bytes()
        assert len(data.splitlines()) == 1 and json.loads(data)["verdict_sha256"] == digest((tree / verdict).read_bytes())
        if key == "repair":
            invoke("repeat-record", tree, record, 0)
            assert (tree / ledger).read_bytes() == data
        shutil.copyfile(tree / ledger, logs / (key + ".ledger"))
        commit(tree, "Commit recorded result")
    else:
        assert not (tree / ledger).exists()
    guard = invoke("guard-" + key, tree, [core, "step", "guard", "--branch", "main", "--revision", "HEAD"], expected)
    assert "not a step" not in (logs / ("guard-" + key + ".out")).read_text()
    git(tree, "bundle", "create", str(logs / (key + ".bundle")), "main")
    if expected is None:
        print("provisional evidence rejection", rc == guard == 1)


if __name__ == "__main__":
    for key in sys.argv[1:]:
        if key == "direct":
            direct()
        elif key in arms:
            check(key)
        else:
            publish(key.removeprefix("publish-"))
