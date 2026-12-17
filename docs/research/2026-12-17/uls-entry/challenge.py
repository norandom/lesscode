import json
from pathlib import Path
import subprocess
import time

folder = Path("challenge")
folder.mkdir()
deep = Path("controls/mixed/nested/deep")
deep.mkdir()
(deep / "read.js").write_bytes(Path("controls/mixed/nested/read.js").read_bytes())
(folder / "bad.js").write_bytes(Path("controls/bad.ts").read_bytes())
(folder / "binding.js").write_bytes(Path("corpus/js/src/version.js").read_bytes().splitlines(keepends=True)[0])
for key, args in [
    ("parse", ["analyze", "--source", "challenge/bad.js"]),
    ("binding", ["analyze", "--source", "challenge/binding.js"]),
    ("under", ["analyze", "--source", str(deep / "read.js")]),
    ("outer", ["measure-scope", "--root", str(deep.parent), "--file", "deep/read.js"]),
    ("inner", ["measure-scope", "--root", str(deep), "--file", "read.js"]),
]:
    command = ["tools/core", "deconvolute", *args, "--lang", "javascript"]
    start = time.time()
    p = subprocess.run(["timeout", "25", *command], capture_output=True)
    with (folder / "log").open("a") as log:
        print(json.dumps([key, p.returncode, start, time.time(), command]), file=log)
    (folder / (key + ".out")).write_bytes(p.stdout)
    (folder / (key + ".err")).write_bytes(p.stderr)
    print(key, p.returncode)
