"""Compare the complete plain-file snapshot with the frozen specimen commit."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

snapshot = Path(sys.argv[1])
base = Path("/trial/comparison/base").read_text().strip()
rows = subprocess.check_output(["git", "ls-tree", "-r", "-z", base]).split(b"\0")
committed = {}
for row in filter(None, rows):
    metadata, path = row.split(b"\t", 1)
    mode, kind, oid = metadata.split()
    assert mode in (b"100644", b"100755") and kind == b"blob"
    committed[path.decode()] = oid.decode()
observed = {}
for path in sorted(snapshot.rglob("*")):
    assert not path.is_symlink()
    if path.is_file():
        data = path.read_bytes()
        observed[path.relative_to(snapshot).as_posix()] = hashlib.sha1(
            f"blob {len(data)}\0".encode() + data
        ).hexdigest()
assert committed == observed
print(json.dumps(dict(base=base, files=observed), sort_keys=True))
