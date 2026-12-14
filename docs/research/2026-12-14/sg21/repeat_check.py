"""Compare complete ordered search decisions and solver receipts across two builds."""
import hashlib
import json
from pathlib import Path
import sys

def load_run(folder):
    stream = (folder / "streams.jsonl").read_bytes()
    digest = hashlib.sha256(stream).hexdigest()
    assert digest == (folder / "stream.sha256").read_text().strip()
    rows = []
    for line in stream.splitlines():
        row = json.loads(line)
        del row["micros"]
        rows.append(row)
    queries = {p.name: p.read_bytes() for p in (folder / "queries").iterdir()}
    return digest, rows, queries

left, right = map(Path, sys.argv[1:])
first, a, queries = load_run(left)
second, b, repeated = load_run(right)
assert a == b and queries == repeated
assert len(a) == 2600 and len(queries) == 80
print(json.dumps(dict(first=first, repeat=second, rows=len(a),
                      query_files=len(queries), excluded_fields=["micros"]), indent=2))
