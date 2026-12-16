"""The controller owns schedule and input expectations outside the submitted records."""
import copy
import hashlib
import json
from pathlib import Path

digest = lambda data: hashlib.sha256(data).hexdigest()
runs = dict(line.split() for line in Path("schedule").read_text().splitlines())
assert len(runs) == len(set(runs.values())) == 21
manifest = Path("inputs.sha256").read_text().splitlines()
prior = {q["case"]: q for q in map(json.loads, Path("requests.jsonl").read_text().splitlines())}
sites = json.loads(Path("sites.json").read_text())
# One-based public read after the caught error. Both Java observations use the same sample.
rows = {"py": [6], "ts": [7], "js": [7], "java": [4, 10], "rs": [6]}


def source(files):
    return digest(json.dumps(sorted(files), separators=(",", ":")).encode())


def planned(lang, arm):
    prefix = f"arms/{lang}/{arm}/"
    files = [(s[66 + len(prefix):], s[:64]) for s in manifest if s[66:].startswith(prefix)]
    assert files
    old = prior[f"{lang}/{arm}"]["observed"]["identity"]
    return dict(run=runs[f"{lang}-{arm}"], source=source(files), stdout=old["stdout"], status=0)


def record(lang, arm):
    root = Path("arms", lang, arm)
    path = Path("fresh", f"{lang}-{arm}")
    files = [(str(p.relative_to(root)), digest(p.read_bytes())) for p in root.rglob("*") if p.is_file()]
    raw = (path / "out").read_bytes()
    receipt = dict(run=(path / "run").read_text().strip(), source=source(files),
                   stdout=digest(raw), status=int((path / "status").read_text()))
    return dict(identity=receipt, body=raw.decode())


def validate(wanted, actual):
    issues = [key for key, value in wanted.items() if actual["identity"].get(key) != value]
    if digest(actual["body"].encode()) != actual["identity"]["stdout"]:
        issues.append("body")
    return issues


def emit(tag, arm, left, right, gap):
    issues = ["base." + s for s in validate(planned(lang, "base"), left)]
    issues += ["candidate." + s for s in validate(planned(lang, arm), right)]
    before, after = [item["body"].splitlines() for item in (left, right)]
    index = positions[-1] if arm == "line" else positions[0]
    message = dict(case=f"{lang}/{tag}", step=prior[f"{lang}/base"]["step"],
                   issues=issues, gap=expected_gap, index=index,
                   submitted_gap=gap, identities=[left["identity"], right["identity"]],
                   bodies=[digest(r["body"].encode()) for r in (left, right)],
                   metadata="intact" if gap == expected_gap else "invalid")
    if not issues:
        assert before[index - 2] == after[index - 2]
        message.update(before=before[index - 1], after=after[index - 1])
    print(json.dumps(message))


for lang, positions in rows.items():
    site = sites[lang]
    expected_gap = dict(reason="unresolved provider", location=site["dispatch"],
                        alternatives=site["providers"], affects=site["affects"])
    base = record(lang, "base")
    for arm in ["equivalent", "restored", "fault"] + (["line"] if lang == "java" else []):
        current = record(lang, arm)
        supplied = prior[f"{lang}/{arm}"]["observed"]["gap"]
        assert supplied == expected_gap
        emit(arm, arm, base, current, supplied)
        for kind in ["provider", "outcome", "location", "missing"]:
            gap = copy.deepcopy(supplied)
            if kind == "provider":
                gap["alternatives"].pop()
            elif kind == "missing":
                gap = None
            else:
                gap.pop("affects" if kind == "outcome" else "location")
            emit(f"{arm}-{kind}", arm, base, current, gap)
    restored = record(lang, "restored")
    equivalent = record(lang, "equivalent")
    assert restored["body"] == equivalent["body"] == base["body"]
    emit("equal-swap", "equivalent", base, restored, expected_gap)
    emit("base-swap", "equivalent", restored, equivalent, expected_gap)
    for field in ["run", "source", "stdout", "status", "body"]:
        for arm in ["equivalent", "fault"]:
            bad = record(lang, arm)
            if field == "body":
                bad["body"] = record(lang, "fault" if arm == "equivalent" else "equivalent")["body"]
            elif field == "status":
                bad["identity"][field] = 124
            else:
                bad["identity"][field] = record(lang, "fault" if arm == "equivalent" else "equivalent")["identity"][field]
            emit(f"{arm}-bad-{field}", arm, base, bad, expected_gap)
