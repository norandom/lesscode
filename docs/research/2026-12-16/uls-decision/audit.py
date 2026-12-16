"""Independent readout from the predeclared case names and the fresh files."""
from pathlib import Path
import hashlib
import json
import sys

if not __debug__:
    sys.exit("assertions required")
kit = Path(__file__).parent
scheduled = dict(line.split() for line in (kit / "schedule").read_text().splitlines())
assert len(scheduled) == len(set(scheduled.values())) == 21
sites = json.loads(Path("sites.json").read_text())
raw = {}
for key, run in scheduled.items():
    folder = Path("fresh", key)
    assert (folder / "run").read_text().strip() == run
    assert (folder / "status").read_text().strip() == "0"
    assert (folder / "start").read_text() < (folder / "end").read_text()
    raw[key] = (folder / "out").read_bytes()
    assert raw[key] == (Path("results", key + "-arms-sample/out")).read_bytes()

positions = {"py": 6, "ts": 7, "js": 7, "rs": 6, "java": 4}
fields = ["run", "source", "stdout", "status", "body"]
damaged = ["provider", "outcome", "location", "missing"]
expected = set()
for lang in positions:
    for arm in ["equivalent", "restored", "fault"] + (["line"] if lang == "java" else []):
        expected.add(f"{lang}/{arm}")
        expected.update(f"{lang}/{arm}-{tag}" for tag in damaged)
    expected.update(f"{lang}/{tag}-swap" for tag in ["base", "equal"])
    for arm in ["equivalent", "fault"]:
        expected.update(f"{lang}/{arm}-bad-{field}" for field in fields)
assert len(expected) == 140
print("case", "metadata", "issues", "individual", "simple", "reviewed", "exit", sep="\t")
requests = Path("decisions.jsonl").read_text().splitlines()
replies = Path("answers.jsonl").read_text().splitlines()
for request, reply in zip(requests, replies, strict=True):
    q, a = json.loads(request), json.loads(reply)
    key = a["case"]
    expected.remove(key)
    assert key == q["case"]
    lang, tag = key.split("/")
    arm = tag.split("-")[0]
    stale = tag.endswith("-swap") or "-bad-" in tag
    fault = arm in {"fault", "line"} and not stale
    metadata = "invalid" if tag.split("-")[-1] in damaged else "intact"
    assert q["metadata"] == metadata
    assert (q["gap"] == q["submitted_gap"]) == (metadata == "intact")
    site = sites[lang]
    assert q["gap"]["alternatives"] == site["providers"]
    assert q["gap"]["affects"] == site["affects"]
    assert q["gap"]["location"] == site["dispatch"]
    problems = []
    if tag == "base-swap":
        problems = ["base.run"]
    elif tag == "equal-swap":
        problems = ["candidate.run", "candidate.source"]
    elif stale:
        field = tag.split("-")[-1]
        problems = ["candidate." + field]
        if field == "stdout":
            problems.append("candidate.body")
    assert q["issues"] == problems
    checks = a["ordinary_checks"]
    if stale:
        assert len(checks) == 1 and "before" not in q and "after" not in q
    else:
        pos = 10 if arm == "line" else positions[lang]
        left, right = [raw[lang + "-" + side] for side in ["base", arm]]
        assert q["bodies"] == [hashlib.sha256(body).hexdigest() for body in (left, right)]
        x, y = left.decode().splitlines(), right.decode().splitlines()
        assert x[pos - 2] == y[pos - 2] and (x[pos - 1] != y[pos - 1]) == fault
        assert (q["before"], q["after"]) == (x[pos - 1], y[pos - 1])
        assert len(checks) == 2 and checks[0]["result"] == ("refused" if fault else "pass")
    assert checks[-1]["result"] == "not_judged" and a["ordinary"] == "not_judged"
    reviewed = a["reviewed_checks"]
    assert reviewed[0]["result"] == "not_judged"
    detail = json.loads(checks[-1]["detail"])
    assert detail == {"gap": q["gap"], "metadata": metadata, "issues": problems}
    assert json.loads(reviewed[0]["detail"].split(": ", 1)[1]) == detail
    if fault:
        assert a["reviewed"] == "refused" and a["exit"] == 1
        assert a["first"]["case"] == key and a["first"]["event"] == pos
        assert len(reviewed) == 2 and reviewed[1]["result"] == "refused"
    else:
        assert a["reviewed"] == "not_judged" and a["exit"] == 2
        assert len(reviewed) == 1 and a["first"] is None
    outcome = "withheld" if stale else checks[0]["result"]
    print(key, metadata, ",".join(problems) or "-", outcome, a["ordinary"], a["reviewed"], a["exit"], sep="\t")
assert not expected
