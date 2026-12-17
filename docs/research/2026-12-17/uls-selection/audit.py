"""Audit execution records and Git objects without running the native build."""
from live import *
from run import verify_run

commands = list(map(json.loads, history.read_text().splitlines()))
events = {label: (code, end-start) for label, _, _, start, end, code in commands}
assert len(events) == len(commands)
remaining = set(events)


def event(label, expected):
    remaining.remove(label)
    code, duration = events[label]
    assert code == expected, label
    assert duration < (90e9 if label.startswith("check-") else 15e9)
    out = (logs / (label + ".out")).read_text()
    assert "not a step" not in out
    return duration


def pair(label, rc, gc):
    event("record-" + label, rc)
    event("guard-" + label, gc)
    print(label, rc, gc)


def validate(state, v, e, output):
    receipt = json.loads(v)
    data = json.loads(e)
    assert state["run"] == receipt["run"] == data["run"]
    assert state["candidate"] == receipt["revision"] == data["revision"]
    assert state["status"] == "observed" and state["verdict_sha256"] == digest(v)
    assert receipt["observation_sha256"] == digest(e)
    assert data["criteria"][0]["observation"] == dict(expected=output, actual=output)


ids = set()
total = 0
for name in ["original", "equivalent", "fault", "protected", "first", "missing", "repair"]:
    arm = "repair" if name == "first" else name
    path = logs / name
    if name != "first":
        verify_run(arm)
    assert (path / decl.name).read_bytes() == (case(arm) / decl).read_bytes()
    state = read(logs / (name + ".selection"))
    v = read(path / verdict.name)
    assert v["run"] == state["run"] and len(v["run"]) == 64 and v["run"] not in ids
    ids.add(v["run"])
    assert v["revision"] == state["candidate"] == git(case(arm), "rev-parse", "HEAD")
    expected = read(prior / arm / verdict.name)
    assert v["result"] == expected["result"]
    ns = event("check-" + name, dict(accepted=0, refused=1, not_judged=2)[v["result"]])
    if name not in ("missing", "repair"):
        total += ns
    for side in ("base-run.json", "step-run.json"):
        def rows(folder):
            run = read(folder / side)
            return run["counts_by_class"], [(m["operator"], m["sha256"], m["class"]) for m in run["mutants"]]
        assert rows(path) == rows(prior / arm)
    if arm != "protected":
        e = read(path / evidence.name)
        assert e["criteria"] == read(prior / arm / evidence.name)["criteria"]
        assert e["run"] == v["run"]
        assert v["observation_sha256"] == digest((path / evidence.name).read_bytes())
    if arm == "missing":
        assert v["reasons"] == ["missing or incomplete observation"]
        assert e["criteria"][0]["exit_code"] == 0
    print(name, v["result"], round(ns/1e9, 3), ns < 60e9)
print("five ns", total, total <= 150e9)
for key, rc in historical.items():
    pair(key, rc, rc)
for key in ("fault", "protected", extra):
    pair(key, 1, 1)
    folder = root / (key + ".git")
    if not folder.exists():
        git(root, "clone", "--bare", "-q", str(logs / (key + ".bundle")), str(folder))
    assert git(folder, "show", "main:" + str(verdict)) == (logs / key / verdict.name).read_text().strip()


def raw(label, path):
    return (logs / label / path.name).read_bytes()


ref = read(old / "reference.json")["output"]
first, second = [read(logs / (n + ".selection")) for n in ("first", "repair")]
for key, state in (("first", first), ("repair", second)):
    validate(state, raw(key, verdict), raw(key, evidence), ref)
assert first["candidate"] == second["candidate"] and first["verdict_sha256"] != second["verdict_sha256"]
for p in (verdict, evidence):
    a, b = [json.loads(raw(key, p)) for key in ("first", "repair")]
    for field in ("run", "observation_sha256"):
        a.pop(field, None)
        b.pop(field, None)
    assert a == b

repo = root / "publication.git"
if not repo.exists():
    git(root, "clone", "--bare", "-q", str(logs / "repair.bundle"), str(repo))
assert git(repo, "rev-parse", "main") == first["candidate"]
for key in ["first"] + tests:
    branch_name = "pub-" + key
    files = git(repo, "ls-tree", "-r", "--name-only", branch_name).splitlines()
    def data(path):
        return subprocess.check_output(["git", "show", f"{branch_name}:{path}"], cwd=repo)
    assert git(repo, "merge-base", "main", branch_name) == first["candidate"]
    rc = int(key not in ("first", "current", "rescue"))
    gc = int(key not in ("first", "current", "disk"))
    pair(key, rc, gc)
    src = "first" if key in ("first", "older") else "repair"
    if key == "rehashed":
        assert json.loads(data(verdict))["observation_sha256"] == digest(data(evidence))
        assert json.loads(data(verdict))["run"] == second["run"]
    else:
        assert data(verdict) == raw(src, verdict)
    if key in ("absent", "rescue"):
        assert str(evidence) not in files
    else:
        assert data(evidence) == raw("first" if key in ("mixed", "rehashed") else src, evidence)
    if not rc:
        event("repeat-" + key, 0)
        assert len(data(ledger).splitlines()) == 1
        assert json.loads(data(ledger))["verdict_sha256"] == digest(data(verdict))
    else:
        assert str(ledger) not in files
    if key == "stale":
        assert data("tests/reference.txt") == (ref + "\n").encode()
assert (logs / "disk.working").read_bytes() == raw("first", evidence)
assert (logs / "rescue.working").read_bytes() == raw("repair", evidence)
event("guard-earlier", 1)
for key in ("none", "copy-first", "copy-repair", "revoked"):
    rc = int(key != "copy-repair")
    pair(key, rc, rc)
event("check-dirty", 3)
assert "differs from what is committed" in (logs / "check-dirty.err").read_text()
dirty = read(logs / "dirty.selection")
assert dirty["run"] not in ids and dirty["status"] == "incomplete"
assert not remaining, remaining
print("commands", len(events), "total ns", sum(t for _, t in events.values()))
print("publication max ns", max(t for label, (_, t) in events.items() if not label.startswith("check-")))


def reject(label, state, v=raw("repair", verdict), e=raw("repair", evidence)):
    try:
        validate(state, v, e, ref)
    except AssertionError:
        print("rejected", label)
        return
    raise AssertionError(label)


altered = json.loads(raw("repair", evidence))
altered["criteria"][0]["observation"]["actual"] = read(old / "fault/cursor.json")["output"]
bad = json.dumps(altered).encode()
updated = json.dumps(dict(json.loads(raw("repair", verdict)), observation_sha256=digest(bad))).encode()
reject("output", dict(second, verdict_sha256=digest(updated)), updated, bad)
reject("run", dict(second, run=first["run"]))
reject("verdict digest", dict(second, verdict_sha256=first["verdict_sha256"]))
