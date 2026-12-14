"""Install the archived scripted model and a local transport in a disposable source copy."""
from pathlib import Path
import sys
src, harness, extra = map(Path, sys.argv[1:])
p = src / 'tools/guide-optimizer/src/adapter.rs'
s = p.read_text().rstrip()
assert s.endswith('}')
fixture = harness.read_text().replace('authoring.repairs = REPAIRS;', 'authoring.repairs = case["replies"].as_array().unwrap().len() - 1;')
p.write_text(s[:-1] + fixture + extra.read_text() + '\n}\n')
