"""Attach locations after scoring so a reviewer can return to the original evidence."""
import json
from pathlib import Path

sample = Path("sample.key").read_text().splitlines()
table = {}
for key, result in zip(Path("key").read_text().splitlines(), Path("answer").read_text().splitlines(), strict=True):
    path, meta = json.loads(key)
    if meta is not None:
        data = json.loads(result)
        conflict = ",".join(f"{kind} {name} PID {pid}" for kind, name, pid in data["conflicts"])
        table[path] = [path, data["finding"], ",".join(data["gaps"]) or "-", conflict or "-"]
for name, paths in [("sample.tsv", sample), ("calls.tsv", sorted(table))]:
    with open(name, "w") as out:
        print("location", "finding", "gaps", "contradictions", sep="\t", file=out)
        for path in paths:
            print(*table[path], sep="\t", file=out)
