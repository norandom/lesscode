"""Cross-check the archive against the actual source bytes and frozen controls."""
from pathlib import Path
import json

root = Path("results")
commands = {k: (d, args, b-a, rc) for k, d, args, a, b, rc in
            map(json.loads, (root / "commands").read_text().splitlines())}
assert len(commands) == 42 and max(c[2] for c in commands.values()) < 20_000_000_000
for k, (d, args, duration, rc) in commands.items():
    if rc == 101:
        assert k.replace("-", " ") in (root / (k + ".err")).read_text()
        assert not (root / (k + ".out")).read_bytes()
    else:
        assert rc == int(k == "protected-tests")
    if not k.endswith("-observe"):
        continue
    arm = k.removesuffix("-observe")
    trace = json.loads((root / (k + ".out")).read_bytes())
    joined = json.loads((root / (arm + ".out")).read_bytes())
    assert trace["attempt"] == joined["attempt"] == args[-2]
    op = "getvalue" if arm in ("fault", "protected") else "read"
    helper = "convert" if arm == "alias" else "want_bytes"
    for case, row in zip(trace["cases"], joined["rows"], strict=True):
        calls = []
        for (span, target, cursor), entry in zip(case["events"], row["calls"], strict=True):
            path, line, left, end, right = span
            assert path == "src/itsdangerous/serializer.py" and line == end
            calls.append(Path(d, path).read_bytes().splitlines()[line-1][left:right].decode())
            assert target == entry["observed"] and cursor == entry["cursor"]
        assert calls == [f"f.{op}()", f"self.loads(f.{op}(), salt)", f"{helper}(s)", "signer.unsign(s)"]
    print(arm, calls, len(joined["rows"]))
print(len(commands), "commands,", sum(c[2] for c in commands.values()), "ns")
