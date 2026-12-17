import hashlib
import json
from pathlib import Path

assert __debug__


def log(folder):
    rows = [json.loads(line) for line in Path(folder, "log").read_text().splitlines()]
    result = {k: rc for k, rc, *_ in rows}
    assert len(result) == len(rows)
    return result


def raw(folder, key, stream="out"):
    return Path(folder, key + "." + stream).read_bytes()


def get(folder, key):
    return json.loads(raw(folder, key))


for folder in ["first", "repeat"]:
    old = "earlier/" + folder
    assert log(folder) == log(old)
    for k in log(folder):
        if k == "mixed":
            assert raw(folder,k) == raw(old,k).replace(b"\"nested/package.json\"",b"\"controls/mixed/nested/package.json\"")
            assert raw(folder,k,"err") == raw(old,k,"err")
            continue
        assert all(raw(folder, k, f) == raw(old, k, f) for f in ["out", "err"]), k
    for p in Path(old, "result").rglob("*"):
        if p.is_file():
            assert p.read_bytes() == Path(folder, p.relative_to(old)).read_bytes()
    print(folder, len(log(folder)), "status match, mixed package path rebased")
assert log("challenge") == {"parse":3, "binding":1, "under":1, "outer":1, "inner":1}
assert b"does not parse" in raw("challenge", "parse", "err")
assert get("challenge", "binding")["blocked"][0]["gaps"][0]["request"] == "./validate.js"
for k in ["outer", "inner", "under"]:
    gap = get("challenge", k)["blocked"][0]
    assert gap["mode"] == "commonjs" and gap["package"] == "controls/mixed/nested/package.json"
print("parent package retained and default import located")
codes = log("extra")
assert len(codes) == 18
for k, rc in codes.items():
    expected = 0
    if k in ["missing", "changed", "changed-scope", "changed-mut", "inserted", "limit"]:
        expected = 3
    if k in ["fresh-conflict", "nested-mutation", "named", "namespace"]:
        expected = 1
    assert rc == expected, (k, rc)
for k in ["changed", "changed-scope", "changed-mut", "inserted"]:
    assert b"stale JavaScript review" in raw("extra", k, "err")
for k in ["named", "namespace"]:
    assert get("extra", k)["blocked"][0]["gaps"][0]["request"] == "./other.js"
assert b"256" in raw("extra","limit","err") and b"incomplete" in raw("extra","missing","err")
assert b"CommonJS" in raw("extra","fresh-conflict") and b"CommonJS" in raw("extra","nested-mutation")
assert not Path("extra/stale").exists() and not Path("extra/rejected").exists()
assert raw("extra","inventory") == raw("extra","repeat")
assert raw("extra","measure") == raw("extra","restored")
assert get("extra","inventory")["snapshot"] != get("extra","new")["snapshot"]
for m in get("extra","mutations")["mutants"]:
    assert hashlib.sha256(Path("extra/generated",m["file"]).read_bytes()).hexdigest() == m["sha256"]
rows = get("extra", "inventory")["inventory"]["files"]
for key in ["src/validate.js", "other/validate.js"]:
    assert any(v.get("declares") == "validate" for *_, v in rows[key]["sites"])
for key, target in [("src/version.js","src/validate.js"), ("test/unit/version.test.js","src/version.js")]:
    assert any(v.get("candidate") == target for *_,v in rows[key]["sites"])
assert rows["test/unit/version.test.js"]["role"] == "test"
assert rows["rollup.config.js"]["role"] == "tool"
real = get("extra","real")["inventory"]["files"]
assert real["dist/esm/bin/uuid"]["role"] == "generated"
assert real["src/bin/uuid"]["sha256"] == real["dist/esm/bin/uuid"]["sha256"]
print("inventory", len(rows), len(real), "files, stale and missing reviews withheld")
