"""One isolated review per immutable root. Compare original bytes and CLI outcomes."""
import json
from pathlib import Path
import shutil
import subprocess
import time
import traceback

assert __debug__
out = Path("results")
out.mkdir()
failures = []
calls = []


def run(key, args, code=0, env=None, tool="tools/core", expected=None):
    assert key not in calls and len(calls) < 180
    calls.append(key)
    start = time.time()
    cmd = [tool, "deconvolute", *args]
    p = subprocess.run(["/usr/bin/timeout", "25", *cmd], capture_output=True,
                       env={"PATH": "/unavailable", **(env or {})})
    (out / (key + ".out")).write_bytes(p.stdout)
    (out / (key + ".err")).write_bytes(p.stderr)
    with (out / "log").open("a") as log:
        print(json.dumps([key, p.returncode, start, time.time(), cmd, env]), file=log)
    assert p.returncode == code, (key, p.returncode, code)
    if expected:
        assert expected.encode() in p.stderr and not p.stdout, key
    return p.stdout


def check(label, test):
    try:
        test()
        print(label, "pass", flush=True)
    except Exception:
        failures.append(label)
        traceback.print_exc()


def compare(row):
    name, code, _, _, args = row
    assert args[0] == "deconvolute"
    run(name, args[1:], code)
    for suffix in [".out", ".err"]:
        file = name + suffix
        assert (out / file).read_bytes() == Path("archive/first", file).read_bytes(), file


def review(key, root):
    data = json.loads(run(key, ["review-javascript", "--root", root]))
    assert data["inventory"]["complete"] is False
    return {"TRIAL_ROOT": root, "TRIAL_SNAPSHOT": data["snapshot"]}


def analyze(path, lang="js"):
    return ["analyze", "--lang", lang, "--source", path]


def gap(key, args, env):
    data = json.loads(run(key, args, 1, env))
    assert not data["passed"]
    return data["blocked"][0]


def admission():
    pack = "source/native/packs/javascript.json"
    args = ["admit-pack", "--lang", "javascript", "--pack"]
    controls = ["--controls", "/kit/controls.json", "--source-root", "corpus/js"]
    run("admit", [*args, pack, *controls])
    weak = json.loads(Path(pack).read_text())
    weak["kinds"]["branch_condition"] = {}
    Path("weak.json").write_text(json.dumps(weak))
    assert b"controls" in run("weak", [*args, "weak.json", *controls], 1)
    run("mismatch", ["admit-pack", "--lang", "typescript", "--pack", pack], 1)


def launcher():
    env = review("inventory", "arms/base")
    for key, path, relation in [("source", "src/bin/uuid", "same bytes"),
                                ("generated", "dist/esm/bin/uuid", "declared")]:
        site = gap(key, analyze("arms/base/" + path), env)["gaps"][0]
        assert site["line"] == 2 and site["request"] == "../uuid-bin.js"
        item = site["bins"][0]
        assert item["relation"] == relation and item["target"]["file"] == "dist/esm/uuid-bin.js"
        assert item["target"]["sha256"] == "daa130ca926ffac9d538d47e82c7b9bbbd894006ab8a90dead255c21c58233cb"


def dependencies():
    root = Path("slice")
    shutil.copytree("corpus/js", root)
    env = review("original", "slice")
    target = root / "src/validate.js"
    args = analyze("slice/src/version.js")
    baseline = run("analyzed", args, env=env)
    target.unlink()
    run("removed", args, 3, env, expected="stale")
    site = gap("lost", args, review("incomplete", "slice"))["gaps"][0]
    assert site["line"] == 1 and site["request"] == "./validate.js" and "missing" in site["reason"]
    shutil.copyfile("corpus/js/src/validate.js", target)
    assert run("recovered", args, env=env) == baseline
    for name, clause in [("side", ""), ("default", "validate from ")]:
        path = root / "src" / (name + ".js")
        path.write_text("import " + clause + "'./validate.js';\n")
        site = gap(name, analyze(str(path)), review(name + "-review", "slice"))["gaps"][0]
        assert site["line"] == 1 and site["request"] == "./validate.js"


def conflicts():
    root = Path("packages")
    deep = root / "nested/deep"
    deep.mkdir(parents=True)
    file = deep / "read.js"
    shutil.copyfile("controls/mixed/read.js", file)
    parent = root / "package.json"
    parent.write_text('{"type":"commonjs"}')
    nested = root / "nested/package.json"
    args = analyze(str(file))
    scope = ["measure-scope", "--lang", "js", "--root", str(deep), "--file", file.name]
    mutate = ["mutate", *args[1:], "--out-dir", "forbidden"]
    env = review("parent", str(root))
    run("narrow", ["review-javascript", "--root", str(deep)], 3, expected="parent package")
    for i, op in enumerate([args, scope, mutate]):
        run(f"unreviewed{i}", op, 3, expected="incomplete")
        g = gap(f"parent{i}", op, env)
        assert g["package"] == "package.json" and "CommonJS" in g["gaps"][0]["reason"]
    run("outside", analyze("corpus/js/src/version.js"), 3, env, expected="outside selected root")
    parent.write_text('{"type":"module"}')
    for i, op in enumerate([args, scope, mutate]):
        run(f"stale{i}", op, 3, env, expected="stale")
    fresh = review("module", str(root))
    good = run("legal", scope, env=fresh)
    nested.write_text('{"type":"commonjs"}')
    run("inserted", scope, 3, fresh, expected="stale")
    new = review("nested", str(root))
    for i, op in enumerate([args, scope, mutate]):
        assert gap(f"nested{i}", op, new)["package"] == "nested/package.json"
    assert not Path("forbidden").exists()
    nested.unlink()
    assert run("restored", scope, env=fresh) == good


def paths():
    root = Path("portable")
    root.mkdir()
    for ext in ["js", "ts"]:
        shutil.copyfile("controls/plain." + ext, root / ("plain." + ext))
    assert (root / "plain.js").read_bytes() == (root / "plain.ts").read_bytes()
    env = review("portable", str(root))
    js = json.loads(run("js", analyze("portable/plain.js"), env=env))
    ts = json.loads(run("ts", analyze("portable/plain.ts", "typescript")))
    assert js["pack_sha256"] != ts["pack_sha256"] and js["lang"] != ts["lang"]
    run("dialect", analyze("portable/plain.ts"), 3, env, expected="extension")
    for name, file in [("case", "PLAIN.js"), ("separator", "a\\b.js"), ("drive", "C:x.js")]:
        (root / file).touch()
        run(name, ["review-javascript", "--root", str(root)], 3, expected="ambiguous portable")
        (root / file).unlink()
    (root / "bad.js").write_text("function f(")
    run("malformed", ["review-javascript", "--root", str(root)], 3, expected="does not parse")


rows = [json.loads(line) for line in Path("archive/first/log").read_text().splitlines()[:20]]
legacy = [row for row in rows if not row[0].startswith("js-")]
assert len(legacy) == 16
for row in legacy:
    check(row[0], lambda: compare(row))
for test in [admission, launcher, dependencies, conflicts, paths]:
    check(test.__name__, test)
print(len(calls), "calls. Failed groups", failures)
assert not failures
