"""Read the preserved commands and Git objects without running Lesscode."""
from run import *

commands = list(map(json.loads, history.read_text().splitlines()))
events = {label: (code, end-start) for label, _, _, start, end, code in commands}
assert len(commands) == len(events) == 51
assert sum(t for _, t in events.values()) < 480e9
total = 0
for arm in controls:
    folder = logs / arm
    verify_run(arm)
    assert (folder / decl.name).read_bytes() == (case(arm) / decl).read_bytes()
    code, ns = events["check-" + arm]
    assert code == (2 if arm == extra else int(arm in ("fault", "protected")))
    assert ns < 90e9
    if arm != extra:
        total += ns
    print(arm, code, read(folder / verdict.name)["result"], round(ns/1e9, 3), ns < 60e9)
failed = list((logs / "protected").glob("first-run-*.log"))
assert len(failed) == 4 and all("test_bad_stream_is_consumed - assert 0 == 3" in p.read_text() for p in failed)
print("five ns", total, "within limit", total <= 150e9)


def bind(raw, entry):
    assert json.loads(entry)["verdict_sha256"] == digest(raw)


def accepted(raw, body, original):
    assert json.loads(raw)["observation_sha256"] == digest(body)
    assert json.loads(body)["criteria"][0]["observation"] == dict(expected=original, actual=original)


for key in keys:
    path = root / "inspect" / key
    if not path.exists():
        git(root, "clone", "-qb", "main", str(logs / (key + ".bundle")), str(path))
    rc, gc = (events[p + key][0] for p in ("record-", "guard-"))
    good = key in ("repair", "old-repair", "old-substitute")
    assert rc == int(not (good or key == "rescue")) and gc == int(not (good or key == "disk"))
    assert "not a step" not in (logs / ("guard-" + key + ".out")).read_text()
    if not rc:
        entry = (logs / (key + ".ledger")).read_bytes()
        assert len(entry.splitlines()) == 1
        bind((path / verdict).read_bytes(), entry)
        if key != "rescue":
            assert (path / ledger).read_bytes() == entry
    else:
        assert not (path / ledger).exists()
    if key.startswith("old-"):
        assert git(path, "rev-parse", "HEAD") == git(case(key), "rev-parse", "HEAD")
    elif key in controls:
        assert (path / verdict).read_bytes() == (logs / key / verdict.name).read_bytes()
        if key != "protected":
            assert (path / evidence).read_bytes() == (logs / key / evidence.name).read_bytes()
    else:
        baseline = git(root / "inspect/repair", "rev-parse", "HEAD~1")
        delta = git(path, "diff", "--name-only", baseline, "HEAD").splitlines()
        changed = [str(evidence)]
        if key == "disk":
            changed = []
        if key == "stale":
            changed = ["tests/reference.txt"]
        if key in ("no-verdict", "unbound", "version"):
            changed = [str(verdict)]
        if key in ("revision", "status", "output"):
            changed.append(str(verdict))
            assert read(path / verdict)["observation_sha256"] == digest((path / evidence).read_bytes())
        assert delta == changed, (key, delta)
        if key == "bytes":
            assert (path / evidence).read_bytes() == (logs / "repair" / evidence.name).read_bytes() + b"\n"
        if key == "version":
            assert read(path / verdict)["receipt"] == "trial-observed-verdict-v2"
        if key == "unbound":
            assert "observation_sha256" not in read(path / verdict)
        if key == "revision":
            assert read(path / evidence)["revision"] == read(logs / "original" / verdict.name)["revision"]
        if key == "status":
            assert read(path / evidence)["criteria"][0]["passed"] is False
        if key == "output":
            assert read(path / evidence)["criteria"][0]["observation"]["actual"] == read(old / "fault/cursor.json")["output"]
        if key in ("absent", "rescue"):
            assert not (path / evidence).exists()
        if key == "no-verdict":
            assert not (path / verdict).exists()
        if key in ("substitute", "passing"):
            src = "fault" if key == "substitute" else "equivalent"
            assert (path / evidence).read_bytes() == (logs / src / evidence.name).read_bytes()
        if key in ("disk", "rescue"):
            src = "fault" if key == "disk" else "repair"
            assert (logs / (key + ".working")).read_bytes() == (logs / src / evidence.name).read_bytes()
    print(key, rc, gc)
assert events["repeat-record"][0] == 0 and b"already" in (logs / "repeat-record.out").read_bytes()
print("publication max ns", max(t for label, (_, t) in events.items() if not label.startswith("check-")))
print("all ns", sum(t for _, t in events.values()))


def reject(label, f):
    try:
        f()
    except AssertionError:
        print("rejected", label)
        return
    raise AssertionError(label)


v = (logs / "repair" / verdict.name).read_bytes()
e = (logs / "repair" / evidence.name).read_bytes()
ref = read(old / "reference.json")["output"]
accepted(v, e, ref)
changed = json.loads(e)
changed["criteria"][0]["observation"]["actual"] = read(old / "fault/cursor.json")["output"]
bad = json.dumps(changed).encode()
renewed = json.dumps(dict(json.loads(v), observation_sha256=digest(bad))).encode()
reject("observation", lambda: accepted(renewed, bad, ref))
reject("digest", lambda: accepted(v, e + b" ", ref))
reject("ledger", lambda: bind(renewed, (logs / "repair.ledger").read_bytes()))
