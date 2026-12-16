"""Compare emitted and executed tests within one archived invocation."""
from hashlib import sha256
import json
import sys


def digest(text):
    return sha256(text.encode()).hexdigest()


def outputs(sources):
    return {"dist/" + name[:-3] + ".js" for name in sources if name.endswith(".test.ts")}


def compare(row):
    gaps, conflicts = set(), []
    start, end = row["start"], row["end"]
    left, right = row["check"]
    if not left <= start < end <= right:
        return {"finding": "gap", "gaps": ["interval"], "conflicts": []}
    names = outputs(row["source"] or [])
    if not names:
        gaps.add("source")
    emitted = {}
    raw = row["build"]
    if not raw or digest(raw) != row["manifest"]:
        gaps.add("build")
    else:
        build = json.loads(raw)
        if (digest(build["cwd"]) != row["worker"] or
                not left // 10**6 <= build["started"] <= build["ended"] <= start // 10**6):
            gaps.add("build")
        else:
            emitted = build["tests"]
            if not names or outputs(build["roots"]) != names or set(emitted) != names:
                gaps.add("emission")

    loads = {}
    payload = json.dumps([row["worker"], start, row["loads"]], separators=(",", ":"))
    if not row["loads"] or digest(payload) != row["anchor"]:
        gaps.add("loader")
    else:
        for pid, path, sha in row["loads"]:
            if (pid, path) in loads or not sha:
                gaps.add("load identity")
            loads[pid, path] = sha

    ran = set()
    for pid, path, stamp, top in row["coverage"] or []:
        if (start // 10**6 <= stamp <= end // 10**6 and
                top["startOffset"] == 0 and top["count"] > 0):
            ran.add((pid, path))
        else:
            gaps.add("coverage")
    if not ran or ran != set(loads):
        gaps.add("coverage")
    joined = ran.intersection(loads)
    if names - {path for pid, path in joined}:
        gaps.add("unobserved")
    for pid, path in sorted(joined):
        if names and path not in names:
            conflicts.append(["extra", path, pid])
        if path in emitted and loads[pid, path] != emitted[path]:
            conflicts.append(["bytes", path, pid])
    finding = "contradict" if conflicts else "gap" if gaps else "agree"
    return {"finding": finding, "gaps": sorted(gaps), "conflicts": conflicts}


for line in sys.stdin:
    print(json.dumps(compare(json.loads(line)), sort_keys=True))
