"""Recheck archived compiler slices with debug names removed and locals renumbered."""
import json
from pathlib import Path
import re
import sys
from inspect_mir import Unsupported, inspect

directory = Path(sys.argv[1])
records = json.loads((directory/"results.json").read_text())
for name, record in records.items():
    mir = (directory/(name+".mir")).read_text()
    try:
        assert inspect(mir) == record["bindings"]
    except Unsupported as exc:
        assert str(exc) == record["refusal"]
    unnamed = re.sub(r"^\s*debug [^\n]*;$", "", mir, flags=re.M)
    def renumber(match):
        n = int(match[1])
        return f"_{n+100}" if n>3 else match[0]
    unnamed = re.sub(r"\b_(\d+)\b", renumber, unnamed)
    try:
        assert inspect(unnamed)["report_slots"] == record["bindings"]["report_slots"]
    except Unsupported:
        assert "refusal" in record
print(f"Verified original and transformed MIR for {len(records)} compiled variants.")
