"""Generate deterministic copies of archived inputs. No build or project execution."""
import hashlib
import json
from pathlib import Path
import shutil


def hashes(root):
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(Path(root).rglob("*")) if p.is_file()}


source, entry, handler = "src/bin/uuid", "dist/esm/bin/uuid", "dist/esm/uuid-bin.js"
for arm in ["base", "equivalent"]:
    expected = json.loads(Path("historical/build", arm + ".json").read_text())
    assert hashes("arms/" + arm) == expected
    assert expected[entry] == expected[source]
    assert expected[handler] == "daa130ca926ffac9d538d47e82c7b9bbbd894006ab8a90dead255c21c58233cb"
for arm in ["missing", "stale", "absent", "nested", "restored"]:
    dest = Path("arms", arm)
    dest.mkdir()
    for name in [source, entry, handler, "package.json"]:
        (dest / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(Path("arms/base", name), dest / name)
Path("arms/missing", entry).unlink()
Path("arms/absent", handler).unlink()
for arm in ["stale", "restored"]:
    shutil.copyfile(Path("arms/equivalent", entry), Path("arms", arm, entry))
shutil.copyfile(Path("arms/base", entry), Path("arms/restored", entry))
Path("arms/nested/dist/esm/package.json").write_text('{"type":"commonjs"}')
shutil.copyfile(Path("arms/base", source), "controls/unknown")
for name in ["nested/read.mjs", "read.cjs", "invalid/read.js"]:
    path = Path("controls/mixed", name)
    path.parent.mkdir(exist_ok=True)
    shutil.copyfile("controls/mixed/read.js", path)
Path("controls/mixed/invalid/package.json").write_text('{"type":')
Path("controls/mixed/literal.js").write_text("""// import './ghost.js';
export function read() { return "import './ghost.js'"; }
""")
Path("controls/mixed/side.js").write_text("/* boot */ import './read.js';\n")
Path("controls/mixed/nested/legal.js").write_text("module.exports = function read(value) { return value; };\n")
Path("controls/mixed/choose.js").write_text("import(process.env.MODULE);\n")
cases = {k: args[1:] for stage, k, _, args in json.loads(Path("out/plan.json").read_text()) if stage == "A2"}


def add(key, file, op="analyze", lang="javascript"):
    args = ["deconvolute", op, "--lang", lang]
    if op == "measure-scope":
        args += ["--root", ".", "--file", file]
    else:
        args += ["--source", file]
    if op == "mutate":
        args += ["--out-dir", "result/" + key, "--limit", "3", "--seed", "237"]
    cases[key] = args


for arm in ["base", "equivalent", "missing", "stale", "absent", "nested", "restored"]:
    add(arm, "arms/" + arm + "/" + source)
for name, path in [("emitted", "arms/base/" + entry), ("unknown", "controls/unknown"),
                   ("conflict", "controls/mixed/nested/read.js"), ("ts", "controls/plain.ts"),
                   ("entry", "arms/base/" + source), ("side", "controls/mixed/side.js")]:
    for op in ["analyze", "measure-scope", "mutate"]:
        add(name + "_" + op, path, op, "js")
for file in ["read.js", "nested/read.mjs", "read.cjs", "invalid/read.js", "nested/legal.js", "literal.js", "choose.js"]:
    add(file.replace("/", "-"), "controls/mixed/" + file)
add("good_mut", "corpus/js/src/version.js", "mutate")
add("malformed", "controls/bad.ts")
cases["mixed"] = ["deconvolute", "measure-scope", "--lang", "javascript", "--root", "controls/mixed",
                  "--file", "read.js", "--file", "nested/read.js"]
cases["saved"] = cases["base"] + ["--out", "result/report.json"]
manifest = {k: hashes(k) for k in ["arms", "controls", "corpus"]}
Path("plan.json").write_text(json.dumps(cases, indent=1) + "\n")
Path("files.json").write_text(json.dumps(manifest, indent=1) + "\n")
print(len(cases), "cases")
