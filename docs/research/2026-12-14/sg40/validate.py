"""Check fresh evidence against the declared Git inputs and independent replay."""
from pathlib import Path
import json
import subprocess as sp
import tempfile

from bind import encode, git, pins, require, required, root, sha, spec
from lower import effects, parse, predict

repo = root / "reply"
declaration = json.loads((repo / spec / "step.json").read_bytes())
arms = {"base": pins["base"], "step": pins["revision"]}


def rebuild(side, rev):
    crate = root / "rebuilt" / side
    (crate / "src").mkdir(parents=True, exist_ok=True)
    sources = {}
    for path in [*declaration["scope"], "Cargo.toml", "Cargo.lock"]:
        data = sp.check_output(["git", "show", rev + ":" + path], cwd=repo)
        sources[path] = sha(data)
        (crate / path).write_bytes(data)
    sp.run(["cargo", "build", "--locked", "--offline"], cwd=crate, check=True, timeout=180)
    return sources


def native_checks(native, evidence):
    verdict = json.loads(native)
    prefix = pins["revision"] + ":"
    scope = {p: git(repo, "rev-parse", prefix + p) for p in declaration["scope"]}
    tests = git(repo, "ls-tree", "-r", pins["revision"], "tests/")
    lines = [line.split("\t")[1] + "\t" + line.split()[2] for line in tests.splitlines()]
    hashes = dict(scope=scope, tests=sha("\n".join(lines).encode()),
                  declaration=git(repo, "rev-parse", prefix + spec + "step.json"))
    common = dict(step="replies", spec="replies", hashes=hashes,
                  revision=pins["revision"], base=pins["base"])
    require(all(verdict[k] == v for k, v in common.items()), "native inputs")
    require(verdict["receipt"] == "step-verdict-v1" and verdict["result"] == "accepted"
            and not verdict["reasons"], "native decision")
    checks = ["declaration and revisions", "changes stay in scope", "pins apart from the change",
              "size", "state frame", "tests and fault runs", "planted faults", "evidence for criteria"]
    require([(c["name"], c["result"]) for c in verdict["checks"]] ==
            [(name, "pass") for name in checks], "native checks")
    for key in ("tokens", "nodes"):
        before, after = verdict["size"][key]
        require(0 < after < before, "size")
    criterion, = declaration["criteria"]
    expected = dict(common, receipt="step-evidence-provisional-v0", provisional=True,
                    criteria=[dict(criterion, exit_code=0, passed=True)])
    require(encode(json.loads(evidence)) == encode(expected), "criterion")
    for path, digest in json.loads(criterion["command"][-1]).items():
        require(sha((root / path).read_bytes()) == digest, path)


def check_model(raw, sources):
    base, step = sources.values()
    require([p for p in base if base[p] != step[p]] == ["src/repair.rs"], "driver change")
    programs = {}
    for side in arms:
        code = (root / "rebuilt" / side / "src/repair.rs").read_bytes()
        prefix, ir = parse(code)
        require(encode(json.loads(raw[side + ".ir.json"])) == encode(ir), "lowering")
        programs[side] = (prefix, effects(ir))
    require(programs["base"] == programs["step"], "effects")
    return {side: json.loads(raw[side + ".ir.json"]) for side in arms}


def rust_replay(raw, baseline):
    with tempfile.TemporaryDirectory(dir=root) as folder:
        for name, data in raw.items():
            (Path(folder) / name).write_bytes(data)
        (Path(folder) / "baseline.jsonl").write_bytes(baseline)
        result = sp.run([root / "verifier/target/debug/lesscode-core"], cwd=folder,
                        stderr=sp.PIPE, timeout=65)
        require(result.returncode == 0, result.stderr.decode().strip())


def verify_outputs(raw, native, proof, baseline):
    require(set(raw) == required, "inventory")
    native_checks(native, raw["evidence.json"])
    sources = {side: rebuild(side, rev) for side, rev in arms.items()}
    expected = dict(base=pins["base"], revision=pins["revision"], cases=399, differences=0,
                    initial_differences=0, prediction_errors=dict(base=0, step=0),
                    sources=sources, solver="unsat", passed=True)
    for side in arms:
        expected[side + "_binary"] = sha((proof / (side + ".exe")).read_bytes())
    require(encode(json.loads(raw["receipt.json"])) == encode(expected), "receipt")
    programs = check_model(raw, sources)
    rust_replay(raw, baseline)
    words = json.loads(raw["inputs.json"])
    predictions = {s: [predict(ir, word) for word in words] for s, ir in programs.items()}
    require(encode(json.loads(raw["predicted.json"])) == encode(predictions), "model")
