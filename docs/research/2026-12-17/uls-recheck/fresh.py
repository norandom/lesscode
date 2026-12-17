def recheck():
    clone = case("new")
    git(root, "clone", "-qb", "pub-current", str(logs / "repair.bundle"), str(clone))
    git(clone, "branch", "main", "HEAD")
    submitted = git(clone, "rev-parse", "HEAD")
    assert not (clone / where).exists()
    pub(clone, "none", "HEAD", 1)
    candidate = git(tree, "rev-parse", "main")
    git(clone, "switch", "-qC", "main", candidate)
    assert not (clone / where).exists() and not git(clone, "status", "--porcelain")
    work = root / "work/fresh"
    invoke("check-fresh", clone, [core, "step", "check", "--declaration", str(decl),
           "--work", str(work), "--workers", "2"], 0)
    state = selected(clone, "fresh")
    previous = read(logs / "repair.selection")
    assert state["candidate"] == previous["candidate"] == candidate
    assert state["run"] != previous["run"] and state["status"] == "observed"
    dst = logs / "fresh"
    dst.mkdir()
    for path in [clone / verdict, clone / evidence, work / "step-run.json", work / "base-run.json"]:
        shutil.copyfile(path, dst / path.name)
    assert read(clone / evidence)["criteria"] == read(logs / "repair" / evidence.name)["criteria"]
    invoke("guard-submitted", clone, guard + [submitted], 1)
    invoke("record-fresh", clone, record, 0)
    invoke("repeat-fresh", clone, record, 0)
    assert len((clone / ledger).read_text().splitlines()) == 1
    commit(clone, "Publish local recheck")
    invoke("guard-fresh", clone, guard + ["HEAD"], 0)
    git(clone, "bundle", "create", str(logs / "fresh.bundle"), "main")
    assert read(tree / where) == previous
