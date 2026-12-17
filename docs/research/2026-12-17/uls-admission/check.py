"""Offline cross-check of compiler results, project tests, process outputs and pre-error state."""
import json
from pathlib import Path
import uuid

assert __debug__
runs = Path("runs")
inputs = [["v5", name, ns] for name, ns in [("example.com", "DNS"), ("café", "URL"),
          (" example.com ", "DNS"), ("example.com", " DNS "), (" example.com ", " DNS ")]]
namespaces = {"URL": uuid.NAMESPACE_URL, "DNS": uuid.NAMESPACE_DNS}


def lines(path):
    return [json.loads(s) for s in path.read_text().splitlines()]


def output(stage, key, code, args=None):
    rows = [r for r in lines(runs / stage / "log") if r[0] == key]
    assert len(rows) == 1 and rows[0][1] == code and (args is None or rows[0][5][-3:] == args)
    path = runs / stage / key
    return path.with_suffix(".stdout").read_bytes(), path.with_suffix(".stderr").read_bytes()


def oracle(stage, key, intent, received):
    _, name, alias = received
    ns = namespaces.get(alias)
    text = str(uuid.uuid5(ns, name)) + "\n" if ns else ""
    rc = 0 if ns else 1
    out, err = output(stage, key, rc, intent)
    assert out == text.encode()
    if ns:
        assert not err
    else:
        assert [x for x in err.splitlines() if b"Error:" in x and not x.startswith(b" ")] == [b"TypeError: Invalid UUID"]
    return ["stdout", text] if ns else ["throw", "TypeError", "Invalid UUID"]


def read(key):
    return json.loads((runs / (key + ".json")).read_text())


base = read("build/base")
reference = []
for arm in ["base", "equivalent", "fault", "name", "repair"]:
    bind, manifest = read(arm), read("build/" + arm)
    assert output("build", arm, 0) == (b"", b"")
    assert set(manifest) == set(base) and bind["hash"] == manifest["dist/esm/uuid-bin.js"]
    assert bind["tests"] and bind["version"] == "5.0.4"
    assert manifest["src/bin/uuid"] == manifest["dist/esm/bin/uuid"]
    changed = {k for k in manifest if manifest[k] != base[k]}
    assert changed == (set() if arm in {"base", "repair"} else {"src/bin/uuid", "dist/esm/bin/uuid"})
    parts, pair = "parts-" + arm, "pair-" + arm
    assert output(parts, "syntax", 0) == (b"", b"")
    suite, err = output(parts, "suite", 0)
    assert not err and b"pass 19\n" in suite and b"fail 0\n" in suite
    differences = []
    for i, intent in enumerate(inputs):
        if i < 2:
            assert output(parts, f"stub{i}", 0, intent) == (b"", b"")
            assert lines(runs / parts / f"stub{i}.events") == [["start", intent], ["stub", intent], ["exit", 0]]
        oracle(parts, f"direct{i}", intent, intent)
        received = [x.strip() if arm == "fault" or (arm == "name" and j == 1) else x for j, x in enumerate(intent)]
        for label in ["plain", "repeat", "trace", "again"]:
            effect = oracle(pair, label + str(i), intent, received)
        ns = str(namespaces.get(received[2], received[2]))
        expected = [["start", intent], ["load", bind["hash"]], ["receive", received],
                    ["call", received[1], ns, []], effect, ["exit", int(effect[0] == "throw")]]
        trace = lines(runs / pair / f"trace{i}.events")
        assert trace == expected == lines(runs / pair / f"again{i}.events")
        if arm == "base":
            reference.append(trace)
        if trace != reference[i]:
            differences.append([i, "state only" if trace[-2:] == reference[i][-2:] else "public"])
    print(arm, "related calls", len(bind["tests"]), "differences", differences)
    assert [d[0] for d in differences] == {"fault": [2, 3, 4], "name": [2, 4]}.get(arm, [])
assert not read("rebound")["tests"]
assert b"ERR_MODULE_NOT_FOUND" in output("missing", "plain0", 1)[1]
sub = lines(runs / "changed.events")
assert sub[1] != reference[0][1] and sub[:1] + sub[2:] == reference[0][:1] + reference[0][2:]
assert (runs / "changed.stdout").read_text() == reference[0][-2][1]
print("rebound detached, missing refused, same-output substitution detected")
