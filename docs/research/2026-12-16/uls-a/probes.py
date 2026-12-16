"""Freeze the argv and expectations. Run each stage once in an empty output directory."""
import datetime
import json
from pathlib import Path
import subprocess
import sys
import time

from prepare import CASES

OUT = Path("out")


def plan():
    rows = []

    def add(stage, name, expected, *args):
        rows.append([stage, name, expected, ["bin/core", *args]])

    for option in ("--version", "deconvolute --help", "deconvolute discover --help",
                   "deconvolute run --help", "step --help", "step plan --help"):
        add("A1", option.replace(" ", "-"), "help", *option.split())

    def command(stage, name, expected, op, lang, *args):
        add(stage, name, expected, "deconvolute", op, "--lang", lang, *args)

    def discover(stage, name, expected, lang, root, file, function, *args, src="src"):
        command(stage, name, expected, "discover", lang, "--root", root,
                "--source-root", src, "--file", file, "--function", function, *args)

    def scope(stage, name, expected, lang, root, files):
        command(stage, name, expected, "measure-scope", lang, "--root", root,
                *(arg for file in files for arg in ("--file", file)))

    for stage in ("A2", "A4"):
        for key, (lang, fun, files, _, _) in CASES.items():
            root = "corpus/" + key
            for i, file in enumerate(files[:2]):
                command(stage, f"{key}-{i}", "unsupported" if key == "js" else "analysis",
                        "analyze", lang, "--source", root + "/" + file)
            scope(stage, key + "-scope", "unsupported" if key == "js" else "scope", lang, root, files)
            extra = ["--test-root", "tests", "--reference", "pyproject.toml"] if key == "py" else []
            discover(stage, key + "-discover", "review" if key == "py" else "choice",
                     lang, root, files[0], fun, *extra)

    def analyze(name, lang, path, expected):
        command("A3", name, expected, "analyze", lang, "--source", path)

    for key in ("py", "ts", "js", "rs", "java"):
        analyze("alias-" + key, key if key != "java" else "JAVA",
                f"corpus/{key}/" + CASES[key][2][0], "unsupported" if key == "js" else "analysis")
    analyze("unknown", "unknown", "controls/plain.ts", "unsupported")
    for name in ("plain.ts", "plain.js", "plain.mjs", "plain.cjs", "view.jsx",
                 "mixed/read.js", "mixed/nested/read.js"):
        analyze("js-" + name.replace("/", "-"), "javascript", "controls/" + name, "unsupported")
    for name in ("plain.ts", "plain.mts", "plain.cts", "plain.js", "plain.mjs", "plain.cjs",
                 "api.d.ts", "mixed/read.js", "mixed/nested/read.js"):
        analyze("ts-" + name.replace("/", "-"), "typescript", "controls/" + name, "syntax-only")
    for name in ("jsx", "tsx"):
        analyze(name, name, "controls/view." + name, "unsupported")
        analyze("ts-" + name, "typescript", "controls/view." + name, "parse-refusal")
    analyze("stub", "python", "controls/full/src/app/stub.pyi", "syntax-only")
    analyze("bad-ts", "typescript", "controls/bad.ts", "parse-refusal")
    analyze("bad-py", "python", "controls/broken/src/a.py", "parse-refusal")
    scope("A3", "mixed", "syntax-only", "typescript", "controls/mixed", ["use.ts", "read.js", "nested/read.js"])
    scope("A3", "malformed", "parse-refusal", "typescript", "controls", ["bad.ts"])
    discover("A3", "short", "choice", "py", "controls/names", "src/a.py", "f")
    discover("A3", "ambiguous", "ambiguity", "python", "controls/names", "src/a.py", "f")
    discover("A3", "located", "review", "python", "controls/names", "src/a.py", "f", "--line", "2")
    discover("A3", "broken", "parse-refusal", "python", "controls/broken", "src/a.py", "f")
    for name in ("full", "truncated", "unchanged", "stale"):
        extra = ["--expect-snapshot", "@full"] if name in ("unchanged", "stale") else []
        discover("A3", name, "stale" if name == "stale" else "review", "python",
                 "controls/changed" if name == "stale" else "controls/full",
                 "src/app/main.py", "f", *extra, src="src/app" if name == "truncated" else "src")
    assert len(rows) <= 150
    return sorted(rows, key=lambda row: row[0])


def resolve(argv):
    if "@full" not in argv:
        return argv
    snapshot = json.loads((OUT / "A3/full.stdout").read_bytes())["snapshot"]
    return [snapshot if arg == "@full" else arg for arg in argv]


def run(stage):
    cases = json.loads((OUT / "plan.json").read_bytes())
    assert cases == plan()
    folder = OUT / stage
    folder.mkdir()
    with (folder / "status.jsonl").open("x") as log:
        for group, name, expected, args in cases:
            if stage != group:
                continue
            cmd = resolve(args)
            start = time.time()
            try:
                result = subprocess.run(cmd, capture_output=True, timeout=30)
                rc, stdout, stderr = result.returncode, result.stdout, result.stderr
            except subprocess.TimeoutExpired as e:
                rc, stdout, stderr = 124, e.stdout or b"", e.stderr or b""
            for suffix, data in [("stdout", stdout), ("stderr", stderr)]:
                (folder / (name + "." + suffix)).write_bytes(data)
            print(json.dumps([name, rc, start, time.time() - start, cmd]), file=log, flush=True)
            print(stage, name, expected, rc)


if __name__ == "__main__":
    if sys.argv[1] == "freeze":
        with (OUT / "plan.json").open("x") as stream:
            json.dump(plan(), stream, indent=1)
    else:
        run(sys.argv[1])
