"""Measure eligibility under the archived criterion's fixed module-prefix check."""
import hashlib
import json
from pathlib import Path
import subprocess as sp
import sys

def git(*args):
    return sp.check_output(["git",*args])

root=Path(sys.argv[1])
pins=json.loads((root/"trusted.json").read_text())
rev=git("rev-parse","v2.5.1^{commit}").decode().strip()
paths=git("ls-tree","-r","--name-only",rev,"native/src").decode().splitlines()
paths=[p for p in paths if p.endswith(".rs")]
eligible=[]
for p in paths:
    content=git("show",rev+":"+p)
    prefix,marker,_=content.partition(b"pub fn verify_stream_preservation(")
    if marker and hashlib.sha256(prefix).hexdigest()==pins["prefix"]:
        eligible.append(p)
assert eligible==["native/src/stream_monitor.rs"]
(root/"results/sg36/inventory.json").write_text(json.dumps(dict(revision=rev,files=len(paths),eligible=eligible),indent=2)+"\n")
