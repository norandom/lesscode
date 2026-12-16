"""Measure the two committed inputs from the disposable crate root."""
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile

base, edit, output = sys.argv[1:]
out = Path(output).resolve()
scope = json.loads(Path(__file__).with_name("plan.json").read_text())["files"]
assert sp.check_output(["git", "diff", "--name-only", base, edit]).splitlines() == [b"src/color.rs"]


def measure(old, new):
    run = sp.run(["core", "deconvolute", "density", "--lang", "rust",
                  "--baseline", old, "--candidate", new], stdout=sp.PIPE)
    data = json.loads(run.stdout)
    assert run.returncode == int(not data["passed"])
    return data


with tempfile.TemporaryDirectory() as work:
    roots = [Path(work) / name for name in ("before", "after")]
    for root, rev in zip(roots, (base, edit)):
        (root / "src").mkdir(parents=True)
        for file in scope:
            src = sp.check_output(["git", "show", f"{rev}:{file}"]).decode()
            if file == "src/lib.rs":
                src = src.replace("#[cfg(test)]\nextern crate rspec;\n", "")
            prod, _, tests = src.partition("#[cfg(test)]\nmod ")
            if root == roots[0]:
                (out / (Path(file).name + ".tests")).write_text(tests)
            else:
                assert tests == (out / (Path(file).name + ".tests")).read_text()
            (root / file).write_text(prod)
            if file == "src/color.rs":
                (root / "mixed.rs").write_text(src)
                (root / "render.rs").write_text(prod.split("impl From<&str>")[0])
        args = [arg for path in scope for arg in ("--file", path)]
        raw = sp.check_output(["core", "deconvolute", "measure-scope", "--lang", "rust",
                               "--root", ".", *args], cwd=root)
        (out / (root.name + ".json")).write_bytes(raw)
        print(root.name, json.loads(raw)["total"])
    rows = {f: measure(roots[0] / f, roots[1] / f) for f in scope + ["mixed.rs", "render.rs"]}
    for side in ("baseline_size", "candidate_size"):
        print(side, {k: sum(rows[f][side][k] for f in scope) for k in ("tokens", "nodes", "lines")})
    for file in ["render.rs", "src/color.rs", "mixed.rs"]:
        row = rows[file]
        print(file, row["baseline_size"], row["candidate_size"], row["verdict"])
    (out / "density.json").write_text(json.dumps(rows, indent=2))
