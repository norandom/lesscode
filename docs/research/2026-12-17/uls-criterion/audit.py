"""Validate the archived decisions without invoking the engine or the specimen."""
from study import *

commands = list(map(json.loads, history.read_text().splitlines()))
events = {label: (code, end-start) for label, _, _, start, end, code in commands}
assert len(events) == len(commands) == 17
assert sum(t for _, t in events.values()) < 420_000_000_000
assert events["direct"][0] == 0
assert read(logs / "reference.json")["output"] == (prev / "original-plain.out").read_text()
for arm in arms:
    tree, folder = root / "cases" / arm, logs / arm
    verify(arm, tree, folder)
    v = read(folder / verdict.name)
    assert git(tree, "rev-parse", "HEAD") == v["revision"]
    assert (tree / decl).read_bytes() == (folder / decl.name).read_bytes()
    config = read(tree / decl)
    assert config.pop("criteria") == [dict(id="stream-position", command=command)]
    assert config == read(root / arm / decl)
    code, ns = events["check-" + arm]
    assert code == int(arm in ("fault", "protected")) and ns < 90_000_000_000
    if arm != "protected":
        assert read(folder / "cursor.json")["cwd"] == f"/trial/work/{arm}/step-run/w1/tree"
    print(arm, v["result"], v["checks"][-1]["name"], round(ns/1e9, 3), "within cost", ns <= 60_000_000_000)


failures = list((logs / "protected").glob("first-run-*.log"))
assert len(failures) == 4 and all("test_bad_stream_is_consumed - assert 0 == 3" in p.read_text() for p in failures)

def linkage(data, raw):
    assert json.loads(data)["verdict_sha256"] == digest(raw)


for key in ["fault", "protected", "repair", "stale", "substitute"]:
    path = root / "inspection" / key
    if not path.exists():
        git(root, "clone", "-qb", "main", str(logs / (key + ".bundle")), str(path))
    arm = key if key in arms else "repair"
    raw = (logs / arm / verdict.name).read_bytes()
    assert (path / verdict).read_bytes() == raw
    rc, gc = (events[p + key][0] for p in ("record-", "guard-"))
    assert rc in (0, 1) and gc in (0, 1)
    if key != "substitute":
        assert rc == gc == int(key != "repair")
    if rc == 0:
        data = (path / ledger).read_bytes()
        assert data == (logs / (key + ".ledger")).read_bytes() and len(data.splitlines()) == 1
        linkage(data, raw)
    else:
        assert not (path / ledger).exists()
    if key in ("stale", "substitute"):
        head = git(path, "rev-parse", "HEAD~1" if rc == 0 else "HEAD")
        assert git(path, "diff", "--name-only", head + "~1", head) == (
            "tests/reference.txt" if key == "stale" else str(evidence))
    if key != "protected":
        source = "fault" if key == "substitute" else arm
        assert (path / evidence).read_bytes() == (logs / source / evidence.name).read_bytes()
        assert (read(path / evidence)["hashes"] == read(path / verdict)["hashes"]) == (key != "substitute")
    print(key, "record", rc, "guard", gc)
assert events["repeat-record"][0] == 0 and b"already" in (logs / "repeat-record.out").read_bytes()
assert b"test file" in (logs / "guard-stale.out").read_bytes()
print("duration ns", sum(n for _, n in events.values()))


def reject(label, check):
    try:
        check()
    except AssertionError:
        print("rejected", label)
        return
    raise AssertionError(label)


for name, field in [("cursor.json", "output"), ("step-run.json", "counts_by_class")]:
    altered = root / ("challenge-" + name)
    shutil.copytree(logs / "fault", altered, dirs_exist_ok=True)
    obj = read(altered / name)
    obj[field] = "changed"
    (altered / name).write_text(json.dumps(obj))
    reject(field, lambda: verify("fault", root / "cases/fault", altered))
reject("verdict digest", lambda: linkage((logs / "repair.ledger").read_bytes(),
                                        (logs / "fault" / verdict.name).read_bytes()))
