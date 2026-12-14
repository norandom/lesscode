"""Independent test tree identities for this frozen Rust specimen."""
import hashlib
import json
from pathlib import Path
import subprocess


def sha(data):
    return hashlib.sha256(data).hexdigest()


paths = subprocess.check_output(["git", "ls-tree", "-r", "--name-only", "HEAD"]).decode().splitlines()
tests = sorted(p for p in paths if "/model/tests/" in "/" + p)
selected = "model/tests/measure.rs"
assert selected in tests
with open("/day/sg12/config.json") as f:
    sources = json.load(f)["files"]
base = {}
working = {}
blobs = {}
for path in tests + sources:
    blobs[path] = subprocess.check_output(["git", "rev-parse", "HEAD:" + path], text=True).strip()
    base[path] = sha(subprocess.check_output(["git", "cat-file", "blob", blobs[path]]))
    working[path] = sha(Path(path).read_bytes())


def aggregate(hashes):
    return sha("\n".join(f"{p}\t{hashes[p]}" for p in tests).encode())


print(json.dumps(dict(tests=tests, sources=sources, blobs=blobs, base=base, working=working,
                      base_tests=aggregate(base), working_tests=aggregate(working)), indent=2))
