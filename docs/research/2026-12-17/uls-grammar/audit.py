"""Recompute the admission, compatibility, selection and mutation observations offline."""
import hashlib
import json
from pathlib import Path

assert __debug__
root = Path("runs")
rows = [json.loads(line) for line in (root / "calls").read_text().splitlines()]
codes = {k: rc for k, rc, *_ in rows}
assert len(codes) == len(rows) and not {124, 137}.intersection(codes.values())
native = sum(args[0].startswith("tools/") for *_, args, folder in rows)
assert native <= 160 and len(rows) - native <= 40
print(native, "CLI calls,", len(rows) - native, "Node calls")


def data(key, suffix="out"):
    return (root / (key + "." + suffix)).read_bytes()


def receipt(key, code=0):
    assert codes[key] == code, (key, codes[key])
    return json.loads(data(key))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def result(key):
    return codes[key], data(key), data(key, "err")


js = "2a49dd0a544eeb3665fb6a2f3cc8169cd8854176b74b2c86a2735b4586d769b1"
ts = "ba9aee82f3663478735c966e7c2020c717c4877e0e4f01a0906d793305c8fb21"
assert codes["absent"] == 3 and b"not supported" in data("absent", "err")
assert not receipt("mismatch", 1)["admitted"]
a = receipt("admit")
assert a["admitted"] and a["pack_sha256"] == js and len(a["checks"]) == 7
assert all(c["pass"] and c["ran"] for c in a["checks"])
old = Path("out/A2")
cases = [json.loads(line) for line in (old / "status.jsonl").read_text().splitlines()]
assert len(cases) == 20
for key, rc, *_ in cases:
    prev = rc, (old / (key + ".stdout")).read_bytes(), (old / (key + ".stderr")).read_bytes()
    assert result("prior-" + key) == prev, key
    assert result("first-" + key) == result("second-" + key), key
    if key not in {"js-0", "js-1", "js-scope"}:
        assert result("first-" + key) == prev, key
assert b"src/index.ts:1:7" in data("first-ts-scope", "err")
assert codes["first-js-discover"] == 3
assert result("alias") == result("first-js-0")
assert {("branch_condition", 4), ("failure_state", 5)} <= {(s["kind"], s["start_line"]) for s in receipt("alias")["sites"]}
scope = receipt("first-js-scope")
assert len(scope["files"]) == 5 and scope["edges"] == [["src/version.js", "version", "src/validate.js", "validate"]]
print("admission 7/7, prior 20/20, four-language compatibility 16/16, clean repeats 20/20")
for key in ["alias", "first-js-1", "first-js-scope", "plain-js", "conflict", "jsx-js", "module", "commonjs", "bin", "unknown", "bin-scope"]:
    value = receipt(key)
    assert value["lang"] == "javascript" and value["pack_sha256"] == js and value.get("passed", True)
for key in ["plain-ts", "typed-ts"]:
    assert receipt(key)["pack_sha256"] == ts
for key in ["typed-js", "jsx-ts", "bad", "bad-scope"]:
    assert codes[key] == 3 and b"does not parse" in data(key, "err")
for key in ["bin", "unknown"]:
    assert not receipt(key)["sites"] and not receipt(key)["gaps"]
assert not receipt("bin-scope")["edges"] and not receipt("bin-mut", 1)["passed"]
assert receipt("dynamic", 1)["gaps"][0]["reason"] == "dynamic code execution"
print("distinct JS/TS parsers, conflict and CommonJS silently passed, static import unrepresented")
outcomes = []
for stem in ["version", "validate"]:
    group = receipt(stem)
    assert group["pack_sha256"] == js and group["seed"] == 236 and not group["invalid_mutants"]
    assert group["mutants_available"] == group["mutants_generated"] == len(group["mutants"])
    for i, record in enumerate(group["mutants"]):
        label = stem + str(i)
        file = root / stem / record["file"]
        assert sha(file) == record["sha256"] and file.read_bytes() != Path(group["source"]).read_bytes()
        parsed = receipt("parse-" + label)
        assert parsed["passed"] and parsed["source"] == str(file) and parsed["pack_sha256"] == js
        if codes[label] == 0:
            assert b"pass 1" in data(label)
            outcome = "survived"
        else:
            assert codes[label] == 1 and b"fail 1" in data(label)
            outcome = "assertion" if b"ERR_ASSERTION" in data(label) else "exception"
            assert outcome == "assertion" or b"TypeError: Invalid UUID" in data(label)
        print(label, record["site"]["start_line"], record["operator"], outcome)
        outcomes.append(outcome)
assert [outcomes.count(k) for k in ["assertion", "exception", "survived"]] == [5, 3, 1]
for key in ["baseline", "restored"]:
    assert codes[key] == codes["message-" + key] == 0 and b"pass 1" in data(key)
err = data("message-version2", "err")
assert codes["version2"] == 0 and codes["message-version2"] == 1 and b"ERR_ASSERTION" in err
assert b"+   message: ''" in err and b"-   message: 'Invalid UUID'" in err
print("message regression: pass, fail, pass")
