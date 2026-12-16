"""Recompute the two-sided expectation from fixed inputs and Python's UUID library."""
import hashlib
import json
from pathlib import Path
import uuid

assert __debug__
runs = Path("runs")
inputs = [["v5", "example.com", "DNS"], ["v5", "café", "URL"],
          ["v5", " example.com ", "DNS"], ["v5", "example.com", " DNS "]]
namespaces = {"URL": uuid.NAMESPACE_URL, "DNS": uuid.NAMESPACE_DNS}
rows = {}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_lines(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


for path in runs.glob("*/log"):
    for key, code, start, end, folder, args, traced, isolated in read_lines(path):
        ident = (path.parent.name, key)
        assert ident not in rows and start < end and end - start < 61
        rows[ident] = code, folder, args, traced, isolated
assert len(rows) == 121


def result(stage, key, expected, argv=None, events=None, isolated=False):
    code, folder, args, traced, stub = rows.pop((stage, key))
    assert code == expected, (stage, key, code)
    assert (traced, stub) == (events is not None, isolated)
    if stage.startswith(("parts-", "pair-")):
        assert folder == "/trial/arms/" + stage.split("-")[1]
    if argv is not None:
        entry = "uuid-bin.js" if key.startswith("direct") else "bin/uuid"
        hook = ["--import", "/kit/probe.mjs"] if traced else []
        assert args == ["/trial/tools/node", *hook, "dist/esm/" + entry, *argv]
    path = runs / stage
    if traced:
        assert read_lines(path / (key + ".events")) == events, (stage, key, "trace")
    return (path / (key + ".stdout")).read_bytes(), (path / (key + ".stderr")).read_bytes()


def expected(argv):
    _, name, alias = argv
    if alias not in namespaces:
        return 1, b"", alias, ["throw", "TypeError", "Invalid UUID"]
    ns = namespaces[alias]
    line = str(uuid.uuid5(ns, name)) + "\n"
    return 0, line.encode(), str(ns), ["stdout", line]


def check_output(actual, code, line):
    out, err = actual
    assert out == line
    if code == 0:
        assert err == b""
    else:
        errors = [s for s in err.splitlines() if b"Error:" in s and not s.startswith(b" ")]
        assert errors == [b"TypeError: Invalid UUID"]


def suite(stage):
    out, err = result(stage, "suite", 0)
    assert not err and b"pass 19\n" in out and b"fail 0\n" in out


def check_arm(arm):
    manifest = json.loads((runs / "build" / (arm + ".json")).read_text())
    tree = Path("arms", arm)
    assert manifest == {str(f.relative_to(tree)): sha(f) for f in tree.rglob("*") if f.is_file()}
    assert result("build", arm, 0) == (b"", b"")
    assert set(manifest) == set(base)
    launcher = "src/bin/uuid"
    for name in manifest:
        if name.startswith("dist/"):
            continue
        file = Path("frozen/base", name)
        if name == launcher and arm in {"equivalent", "fault"}:
            file = Path("frozen/variants", arm)
        assert sha(file) == manifest[name]
    assert manifest[launcher] == manifest["dist/esm/bin/uuid"]
    different = {name for name in manifest if manifest[name] != base[name]}
    assert different == ({launcher, "dist/esm/bin/uuid"} if arm in {"equivalent", "fault"} else set())
    receiver = manifest["dist/esm/uuid-bin.js"]
    parts, pair = "parts-" + arm, "pair-" + arm
    assert result(parts, "syntax", 0) == (b"", b"")
    suite(parts)
    for i, intent in enumerate(inputs):
        if i < 2:
            stub = [["start", intent], ["stub", intent], ["exit", 0]]
            assert result(parts, f"stub{i}", 0, intent, stub, True) == (b"", b"")
        rc, line, _, _ = expected(intent)
        check_output(result(parts, f"direct{i}", rc, intent), rc, line)
        received = inputs[0] if arm == "fault" and i in {2, 3} else intent
        code, output, namespace, effect = expected(received)
        events = [["start", intent], ["load", receiver], ["receive", received],
                  ["call", received[1], namespace, []], effect, ["exit", code]]
        for label in ["plain", "repeat", "trace", "again"]:
            trace = events if label in {"trace", "again"} else None
            check_output(result(pair, label + str(i), code, intent, trace), code, output)
        assert ((rc, line) != (code, output)) == (received != intent)
        print(arm, i, code, output.decode().strip() or "Invalid UUID")


base = json.loads((runs / "build/base.json").read_text())
for arm in ["base", "equivalent", "fault", "repair"]:
    check_arm(arm)
suite("missing")
missing = Path("arms/missing")
original = dict(base)
handler = "dist/esm/uuid-bin.js"
original[handler + ".withheld"] = original.pop(handler)
assert original == {str(f.relative_to(missing)): sha(f) for f in missing.rglob("*") if f.is_file()}
assert result("missing", "stub0", 0) == (b"", b"")
out, err = result("missing", "plain0", 1, inputs[0])
assert not out and b"ERR_MODULE_NOT_FOUND" in err and b"uuid-bin.js" in err
print("missing handler: unresolved, isolated syntax and suite pass")

prior = Path("out/A2")
statuses = {row[0]: row for row in read_lines(prior / "status.jsonl")}
for lang in ["py", "ts", "js", "java", "rs"]:
    for suffix in ["0", "scope", "discover"]:
        key = lang + "-" + suffix
        _, code, _, _, args = statuses[key]
        assert rows["native", key][2] == args
        assert result("native", key, code) == tuple(
            (prior / (key + "." + stream)).read_bytes() for stream in ["stdout", "stderr"])
print("15 of 15 A2 command, exit and byte comparisons match")
assert b"Unsupported language 'javascript'" in result("native", "launcher", 3)[1]
assert b"src/index.ts:1:7" in result("native", "all", 3)[1]
data = json.loads(result("native", "node", 0)[0])
assert data["receipt"] == "scope-calls-v2" and len(data["files"]) == 22
assert ["src/v5.ts", "v5", "src/v35.ts", "v35"] in data["edges"]
assert not any("src/uuid-bin.ts" in edge for edge in data["edges"])
assert not rows
print("JS launcher unsupported, TS barrel refused, Node subset has no handler edge")
