event("check-fresh", 0)
event("guard-submitted", 1)
pair("fresh", 0, 0)
event("repeat-fresh", 0)
fresh = read(logs / "fresh.selection")
assert fresh["run"] not in ids and fresh["run"] != dirty["run"]
assert fresh["candidate"] == second["candidate"]
v, e = raw("fresh", verdict), raw("fresh", evidence)
validate(fresh, v, e, ref)
assert json.loads(e)["criteria"] == json.loads(raw("repair", evidence))["criteria"]
for side in ("base-run.json", "step-run.json"):
    def mutations(key):
        row = read(logs / key / side)
        return row["counts_by_class"], [(m["operator"], m["sha256"], m["class"]) for m in row["mutants"]]
    assert mutations("fresh") == mutations("repair")
repo = root / "fresh.git"
if not repo.exists():
    git(root, "clone", "--bare", "-q", str(logs / "fresh.bundle"), str(repo))
assert git(repo, "rev-parse", "main^") == fresh["candidate"]
for path, value in [(verdict, v), (evidence, e)]:
    assert subprocess.check_output(["git", "show", "main:" + str(path)], cwd=repo) == value
line, = git(repo, "show", "main:" + str(ledger)).splitlines()
assert json.loads(line)["verdict_sha256"] == digest(v)
