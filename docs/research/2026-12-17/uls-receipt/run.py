from cases import *


def verify_run(arm):
    path = logs / arm
    tree = case(arm)
    prior = "original" if arm == extra else arm
    before = old / prior
    v = read(path / verdict.name)
    prior_v = read(before / verdict.name)
    def outcomes(data):
        return [(c["name"], c["result"]) for c in data["checks"]]
    assert v["revision"] == git(tree, "rev-parse", "HEAD")
    assert v["hashes"]["declaration"] == git(tree, "rev-parse", f"HEAD:{decl}")
    for key in ("base", "size", "functions_run", "functions", "unmatched_functions"):
        assert v[key] == prior_v[key]
    for key in ("scope", "tests"):
        assert v["hashes"][key] == prior_v["hashes"][key]
    for side in ["step-run.json", "base-run.json"]:
        current, previous = read(path / side), read(before / side)
        for key in ("pack_sha256", "incomplete", "counts_by_class", "source_files_sha256", "void"):
            assert current[key] == previous[key], (arm, side, key)
        def mutants(r):
            return [(m["operator"], m["sha256"], m["class"]) for m in r["mutants"]]
        assert mutants(current) == mutants(previous)
    if arm == "protected":
        assert outcomes(v) == outcomes(prior_v) and v["result"] == "refused"
        assert not (path / evidence.name).exists()
        return
    e = read(path / evidence.name)
    assert v["receipt"] == "trial-observed-verdict-v1" and e["receipt"] == "trial-observation-v1"
    assert v["observation_sha256"] == digest((path / evidence.name).read_bytes())
    assert all(v[k] == e[k] for k in ("base", "revision", "hashes", "step", "spec"))
    row, = e["criteria"]
    if arm == extra:
        assert v["result"] == "not_judged" and row["exit_code"] == 0
        assert not row["passed"] and "observation" not in row
        return
    assert v["result"] == prior_v["result"] and outcomes(v) == outcomes(prior_v)
    obs = read(path / "cursor.json")
    assert obs == read(before / "cursor.json")
    assert row.pop("observation") == dict(expected=read(old / "reference.json")["output"], actual=obs["output"])
    assert [row] == read(before / evidence.name)["criteria"]


def run_check(arm):
    tree, work, path = case(arm), root / "work" / arm, logs / arm
    path.mkdir()
    status = invoke("check-" + arm, tree, [core, "step", "check", "--declaration", str(decl),
                    "--work", str(work), "--workers", "2"], None)
    for p in [tree / decl, tree / verdict, tree / evidence, *work.glob("*.json"), *work.rglob("cursor.json")]:
        if p.is_file():
            assert not (path / p.name).exists()
            shutil.copyfile(p, path / p.name)
    if arm == "protected":
        for p in work.glob("step-run/first-run-*.log"):
            shutil.copyfile(p, path / p.name)
    assert status == (2 if arm == extra else int(arm in ("fault", "protected")))
    verify_run(arm)


def vary(key):
    tree = case(key)
    git(root, "clone", "-qb", "main", str(case("repair")), str(tree))
    git(tree, "switch", "-qC", "main", "HEAD~1")
    e, v = tree / evidence, tree / verdict
    original = e.read_bytes()
    if key == "stale":
        with (tree / "tests/reference.txt").open("a") as out:
            print(file=out)
    elif key in ("absent", "rescue"):
        e.unlink()
    elif key == "no-verdict":
        v.unlink()
    elif key in ("substitute", "passing", "disk"):
        source = "equivalent" if key == "passing" else "fault"
        shutil.copyfile(logs / source / e.name, e)
    elif key == "bytes":
        e.write_bytes(original + b"\n")
    else:
        body = read(v)
        if key == "unbound":
            del body["observation_sha256"]
        elif key == "version":
            body["receipt"] = "trial-observed-verdict-v2"
        else:
            data = read(e)
            row = data["criteria"][0]
            if key == "revision":
                data["revision"] = read(logs / "original" / v.name)["revision"]
            elif key == "status":
                row.update(exit_code=1, passed=False)
            else:
                assert key == "output"
                row["observation"]["actual"] = read(old / "fault/cursor.json")["output"]
            e.write_text(json.dumps(data, indent=2))
            body["observation_sha256"] = digest(e.read_bytes())
        v.write_text(json.dumps(body, indent=2))
    if key != "disk":
        commit(tree, key)
    if key == "rescue":
        e.write_bytes(original)
    if key in ("disk", "rescue"):
        shutil.copyfile(e, logs / (key + ".working"))


def publication(key):
    tree = case(key)
    if key in changes:
        vary(key)
    elif key in controls:
        commit(tree, "Commit evidence")
    old_ok = key in ("old-repair", "old-substitute")
    record = [core, "step", "record", "--declaration", str(decl)]
    rc = invoke("record-" + key, tree, record, None)
    if rc == 0:
        data = (tree / ledger).read_bytes()
        assert len(data.splitlines()) == 1
        assert json.loads(data)["verdict_sha256"] == digest((tree / verdict).read_bytes())
        if key == "repair":
            invoke("repeat-record", tree, record, 0)
            assert (tree / ledger).read_bytes() == data
        (logs / (key + ".ledger")).write_bytes(data)
        if key == "repair":
            commit(tree, "Commit ledger")
    guard = [core, "step", "guard", "--branch", "main", "--revision", "HEAD"]
    gc = invoke("guard-" + key, tree, guard, None)
    git(tree, "bundle", "create", str(logs / (key + ".bundle")), "main")
    assert rc == int(not (old_ok or key in ("repair", "rescue")))
    assert gc == int(not (old_ok or key in ("repair", "disk")))
    assert not rc or not (tree / ledger).exists()
    assert "not a step" not in (logs / ("guard-" + key + ".out")).read_text()


keys = ["old-" + k for k in legacy] + ["fault", "protected", extra, "repair"] + changes
if __name__ == "__main__":
    for key in controls:
        run_check(key)
    for key in keys:
        publication(key)
