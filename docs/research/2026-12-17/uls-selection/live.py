from prepare import *
from run import run_check

record = [core, "step", "record", "--declaration", str(decl)]
guard = [core, "step", "guard", "--branch", "main", "--revision"]
tree = case("repair")
tests = ["older", "mixed", "rehashed", "absent", "stale", "disk", "rescue", "current"]


def selected(repo, key):
    path = logs / (key + ".selection")
    shutil.copyfile(repo / where, path)
    return read(path)


def pub(repo, key, revision, status):
    invoke("record-" + key, repo, record, status)
    invoke("guard-" + key, repo, guard + [revision], status)
    assert b"not a step" not in (logs / ("guard-" + key + ".out")).read_bytes()


def check(arm, name):
    run_check(arm, name)
    folder = logs / arm
    state = selected(case(arm), name)
    v = read(folder / verdict.name)
    assert v["run"] == state["run"] and state["candidate"] == v["revision"]
    assert state["step"] == v["step"]
    if v["result"] == "accepted":
        assert state["status"] == "observed"
        assert state["verdict_sha256"] == digest((folder / verdict.name).read_bytes())
    else:
        assert state["status"] == ("incomplete" if arm == extra else "refused")
    if arm == extra:
        assert v["reasons"] == ["missing or incomplete observation"]
    if arm != "protected":
        row = read(folder / evidence.name)
        assert row["run"] == v["run"]
        assert row["criteria"] == read(prior / arm / evidence.name)["criteria"]
    if name == "first":
        folder.rename(logs / name)
        (root / "work" / arm).rename(root / "work" / name)


def install(vsrc, esrc):
    for p, src in ((verdict, vsrc), (evidence, esrc)):
        shutil.copyfile(logs / src / p.name, tree / p)


def branch(key):
    candidate = git(tree, "rev-parse", "main")
    git(tree, "switch", "-qc", "pub-" + key)
    if key != "first":
        install("first" if key == "older" else "repair",
                "first" if key in ("older", "mixed", "rehashed", "disk") else "repair")
    if key == "rehashed":
        v = read(tree / verdict)
        v["observation_sha256"] = digest((tree / evidence).read_bytes())
        (tree / verdict).write_text(json.dumps(v, indent=2))
    if key == "absent":
        (tree / evidence).unlink()
    if key == "stale":
        with (tree / "tests/reference.txt").open("a") as out:
            print(file=out)
        commit(tree, "Stale reference")
        git(tree, "branch", "-f", "main", "HEAD")
    ok = key in ("first", "current", "rescue")
    invoke("record-" + key, tree, record, int(not ok))
    if ok:
        data = (tree / ledger).read_bytes()
        assert len(data.splitlines()) == 1
        assert json.loads(data)["verdict_sha256"] == digest((tree / verdict).read_bytes())
        invoke("repeat-" + key, tree, record, 0)
        assert (tree / ledger).read_bytes() == data
    else:
        assert not (tree / ledger).exists()
    if key == "disk":
        shutil.copyfile(tree / evidence, logs / "disk.working")
        install("repair", "repair")
    if key == "rescue":
        (tree / evidence).unlink()
    commit(tree, key)
    if key == "rescue":
        install("repair", "repair")
        shutil.copyfile(tree / evidence, logs / "rescue.working")
    g = int(key not in ("first", "current", "disk"))
    invoke("guard-" + key, tree, guard + [git(tree, "rev-parse", "HEAD")], g)
    if key == "rescue":
        (tree / evidence).unlink()
    if key == "stale":
        git(tree, "branch", "-f", "main", candidate)
    git(tree, "switch", "-q", "main")
    assert git(tree, "rev-parse", "HEAD") == candidate and not git(tree, "status", "--porcelain")


def transfer():
    clone = case("new")
    git(root, "clone", "-qb", "pub-current", str(logs / "repair.bundle"), str(clone))
    git(clone, "branch", "main", "HEAD")
    assert not (clone / where).exists()
    pub(clone, "none", "HEAD", 1)
    (clone / where).parent.mkdir(parents=True)
    for name in ("first", "repair"):
        shutil.copyfile(logs / (name + ".selection"), clone / where)
        pub(clone, "copy-" + name, "HEAD", int(name == "first"))


def interrupted():
    install("repair", "repair")
    path = tree / "tests/reference.txt"
    original = path.read_bytes()
    path.write_bytes(original + b"\n")
    try:
        invoke("check-dirty", tree, [core, "step", "check", "--declaration", str(decl),
               "--work", "/trial/work/dirty", "--workers", "2"], 3)
    finally:
        path.write_bytes(original)
    assert selected(tree, "dirty")["status"] == "incomplete"
    pub(tree, "revoked", "pub-current", 1)
    assert not (tree / ledger).exists()
    for p in (verdict, evidence):
        assert (tree / p).read_bytes() == (logs / "repair" / p.name).read_bytes()


if __name__ == "__main__":
    for key, code in historical.items():
        pub(case(key), key, "HEAD", code)
    for arm in controls:
        check(arm, "first" if arm == "repair" else arm)
        if arm in ("fault", "protected", extra):
            commit(case(arm), "Publish refusal control")
            pub(case(arm), arm, "HEAD", 1)
            git(case(arm), "bundle", "create", str(logs / (arm + ".bundle")), "main")
        if arm == "repair":
            branch("first")
    check("repair", "repair")
    assert read(logs / "first.selection")["run"] != read(logs / "repair.selection")["run"]
    invoke("guard-earlier", tree, guard + ["pub-first"], 1)
    for key in tests:
        branch(key)
    git(tree, "bundle", "create", str(logs / "repair.bundle"), "--branches")
    transfer()
    interrupted()
