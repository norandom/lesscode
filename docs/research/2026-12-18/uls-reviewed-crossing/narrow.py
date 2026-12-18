import json
from pathlib import Path
import subprocess
import time

assert __debug__
records = Path("records")
for arm in ["base", "caller", "callee", "both", "restored", "missing"]:
    dest = records / arm
    start = time.time()
    cmd = ["/trial/tools/core", "deconvolute", "analyze", "--lang", "js", "--source", "uuid"]
    p = subprocess.run(cmd, cwd=Path("arms", arm, "dist/esm/bin"), capture_output=True,
                       env={"PATH": "/absent"}, timeout=25)
    row = [arm, start, time.time(), cmd, p.returncode, p.stdout.decode(), p.stderr.decode()]
    (dest / "unreviewed.json").write_text(json.dumps(row))
    assert p.returncode == 3 and not p.stdout and b"incomplete JavaScript review" in p.stderr
    print(arm, "unreviewed analysis refused")
for i in range(4):
    def events(arm):
        return list(map(json.loads, (records / arm / f"{i}.events").read_text().splitlines()))
    base, both = events("base"), events("both")
    assert base[0] == both[0] and base[2] != both[2] and base[3:] == both[3:]
    for key, rows in [("base", base), ("both", both)]:
        manifest = json.loads((records / key / "manifest").read_text())
        assert rows[1] == ["load", manifest["dist/esm/uuid-bin.js"]]
        other = json.loads((records / ("both" if key == "base" else "base") / "manifest").read_text())
        for path in ["src/bin/uuid", "src/uuid-bin.ts", "dist/esm/bin/uuid", "dist/esm/uuid-bin.js"]:
            assert manifest[path] != other[path]
print("four differing receives and identical downstream calls, results and exits")
