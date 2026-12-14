"""Re-run the original SG23 control with only its top-level seed list changed."""
import json
from pathlib import Path

source = Path("sg23.py").read_text().replace("range(16300, 16320)", "range(16600, 16620)")
source = source.replace('["control", "feedback"]', '["control"]')
exec(compile(source, "sg23-control.py", "exec"), {"__name__": "__main__"})
reference = [json.loads(row) for row in Path("results/streams.jsonl").read_text().splitlines()]
controls = []
for row in Path("first/streams.jsonl").read_text().splitlines():
    record = json.loads(row)
    if record["arm"] == "control":
        assert record.pop("bit") is None
        controls.append(record)
assert len(reference) == 1320 and reference == controls
files = sorted(Path("results/queries").iterdir())
assert len(files) == 80
for p in files:
    assert p.read_bytes() == (Path("first/queries")/p.name).read_bytes()
print("Original control matched all 1,320 ordered decisions and 80 query/answer files.")
