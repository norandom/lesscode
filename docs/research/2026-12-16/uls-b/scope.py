"""Preserve original A2 decisions alongside the new cases."""
import datetime
import json
from pathlib import Path
import subprocess
import time

out = Path("/results")
now = lambda: datetime.datetime.now(datetime.timezone.utc).isoformat()


def run(name, args):
    start, t = now(), time.monotonic()
    try:
        proc = subprocess.run(["tools/core", *args], capture_output=True, timeout=30)
        status, stdout, stderr = proc.returncode, proc.stdout, proc.stderr
    except subprocess.TimeoutExpired as e:
        status, stdout, stderr = 124, e.stdout or b"", e.stderr or b""
    (out / (name + ".out")).write_bytes(stdout)
    (out / (name + ".err")).write_bytes(stderr)
    print(json.dumps([name, start, round(time.monotonic() - t, 3), status, args]), flush=True)


for phase, name, _, cmd in json.loads(Path("out/plan.json").read_text()):
    if phase == "A2" and name.endswith("-scope"):
        run("A-" + name, cmd[1:])

for lang, ext, entry, function in [
    ("python", "py", "src/itsdangerous/serializer.py", "load"),
    ("typescript", "ts", "src/v4.ts", "v4"),
    ("javascript", "js", "src/v4.js", "v4"),
    ("java", "java", "src/main/java/org/apache/commons/csv/Lexer.java", "nextToken"),
    ("rust", "rs", "src/bits.rs", "push_alphanumeric_data"),
]:
    root = Path("cases", ext)
    files = sorted(str(f.relative_to(root)) for f in root.rglob("*." + ext)
                   if not {"test", "tests"} & set(f.parts))
    common = ["--lang", lang, "--root", str(root)]
    run(ext + "-scope", ["deconvolute", "measure-scope", *common,
                         *[v for f in files for v in ("--file", f)]])
    run(ext + "-discover", ["deconvolute", "discover", *common,
                            "--source-root", "src", "--file", entry, "--function", function,
                            "--test-root", "tests" if ext == "py" else "test"])
