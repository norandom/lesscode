"""Verify the frozen observations and emit the Group A matrix without invoking core."""
import hashlib
import json
from pathlib import Path

from probes import OUT, plan, resolve


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest(name, check=True):
    entries = {}
    for line in (OUT / (name + ".sha256")).read_text().splitlines():
        sha, file = line.split(maxsplit=1)
        if check:
            assert digest(Path(file)) == sha, file
        entries[file] = sha
    return entries


def verify(stage, name, expected, cmd, code, stdout, stderr):
    if expected == "help":
        assert code == 0 and stdout and not stderr
        return "-", "help/version", "-"
    requested = cmd[cmd.index("--lang") + 1]
    actual = {"py": "python", "ts": "typescript", "rs": "rust"}.get(requested, requested.lower())
    refusals = {"choice": "invalid value", "unsupported": "Unsupported language",
                "ambiguity": "ambiguous f", "stale": "stale discovery snapshot",
                "parse-refusal": "the source does not parse"}
    if expected in refusals or name == "ts-scope":
        assert code == 3 and not stdout
        assert refusals.get(expected, "src/index.ts:1:7: the source does not parse") in stderr.decode()
        return "-", "refused", "-"
    assert code == 0 and not stderr, (stage, name)
    data = json.loads(stdout)
    pack = packs[f"source/native/packs/{actual}.json"]
    assert data.get("inventory", data)["pack_sha256"] == pack
    if cmd[2] == "discover":
        assert data["receipt"] == "responsibility-discovery-v1"
        assert data["review_required"] and not data["complete"] and data["direct_hops"] == 1
        root = cmd[cmd.index("--root") + 1]
        inventory = data["inventory"]
        assert data["visited"] == len(inventory["files"])
        for file, meta in inventory["files"].items():
            assert meta["sha256"] == files[root + "/" + file]
        for file, sha in inventory["references"].items():
            assert sha == files[root + "/" + file]
        if name == "py-discover":
            assert data["visited"] == 6 and len(data["calls"]["direct_tests"]) == 2
        if name == "located":
            assert data["seed"]["line"] == 2
        if name in ("full", "truncated"):
            assert data["calls"]["outgoing"][0]["resolver"] == (
                "resolved" if name == "full" else "unresolved")
    else:
        assert data["lang"] == actual
        if cmd[2] == "analyze":
            assert data["receipt"] == "deconvolution-analysis-v2" and data["source"] == cmd[-1]
            assert data["passed"] and not data["gaps"]
        else:
            assert data["receipt"] == "scope-calls-v2" and data["root"] == cmd[cmd.index("--root") + 1]
            assert sorted(data["files"]) == sorted(cmd[i+1] for i, v in enumerate(cmd) if v == "--file")
            if name == "mixed":
                assert {edge[2] for edge in data["edges"]} == {"read.js", "nested/read.js"}
    return actual, data["receipt"], pack


def disposition(name, expected):
    if name == "ts-scope":
        return "blocked at type star export"
    if name == "mixed":
        return "two candidates for one import"
    return {"help": "interface only", "choice": "refused as intended, exit 3 vs 2",
            "unsupported": "unavailable", "analysis": "structural only",
            "scope": "name edges only", "review": "incomplete review",
            "syntax-only": "no runtime claim", "ambiguity": "line required",
            "stale": "stale refused", "parse-refusal": "syntax refused"}[expected]


if not __debug__:
    raise SystemExit("Run with assertions enabled")
manifest("freeze")
files = manifest("files")
packs = manifest("build-inputs", False)
assert set(files) == {str(p) for key in ("controls", "corpus") for p in Path(key).rglob("*") if p.is_file()}
assert json.loads((OUT / "plan.json").read_bytes()) == plan()
print("stage\tcase\toperation\trequested\tprediction\texit\tactual\treceipt\tdisposition\tpack_sha256\tdiagnostic")
runs = {}
for group in ("A1", "A2", "A3", "A4"):
    folder = OUT / group
    logs = (folder / "status.jsonl").read_text().splitlines()
    cases = [row for row in plan() if row[0] == group]
    for (_, name, expected, args), log in zip(cases, logs, strict=True):
        label, code, start, duration, cmd = json.loads(log)
        assert label == name and cmd == resolve(args) and 0 <= duration <= 30
        stdout, stderr = [(folder / (name + "." + ext)).read_bytes() for ext in ("stdout", "stderr")]
        actual, receipt, pack = verify(group, name, expected, cmd, code, stdout, stderr)
        runs[group, name] = (code, stdout, stderr)
        if group == "A4":
            assert runs[group, name] == runs["A2", name], name
        op, lang = (cmd[2], cmd[4]) if group != "A1" else ("help/version", "-")
        print(group, name, op, lang, expected, code, actual, receipt, disposition(name, expected),
              pack, stderr.decode().splitlines()[0] if stderr else "-", sep="\t")
assert len(runs) == 85
for key in ("py", "ts", "rs", "java"):
    assert runs["A3", "alias-" + key] == runs["A2", key + "-0"]
assert runs["A3", "unchanged"] == runs["A3", "full"]
for name in ("plain.js", "plain.mjs", "plain.cjs", "plain.mts", "plain.cts",
             "mixed/read.js", "mixed/nested/read.js"):
    data = runs["A3", "ts-" + name.replace("/", "-")][1]
    assert data.replace(name.encode(), b"plain.ts") == runs["A3", "ts-plain.ts"][1]
