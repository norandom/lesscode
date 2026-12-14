"""Research criterion: validate the extracted edit by compiling its reconstruction."""
import hashlib
from itertools import product
import json
from pathlib import Path
import re
import subprocess as sp
import tempfile

from compare import compare
from inspect_mir import Unsupported, function, require
from vectors import extract
from writers import joined

root = Path("/trial")
repo = root / "specimen"
module = "src/stream_monitor.rs"
declaration = ".kiro/specs/streams/step.json"
out = Path(tempfile.mkdtemp(dir=root / "proofs"))
receipt = {"passed": False}
trusted = json.loads((root / "trusted.json").read_text())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def git(*args):
    return sp.check_output(["git", "-C", repo, *args])


def render(model):
    """Fill only the four operands per writer on an audited reporting path."""
    skeleton = (root / "template.rs").read_text()
    start = skeleton.index("    for event in baseline {")
    end = skeleton.index("    for (sink, (base_text, cand_text))", start)
    loops = []
    for writer in model["writers"]:
        source = {1: "baseline", 2: "candidate"}[writer["input"]]
        key = ("sink", "payload")[writer["key"]]
        value = ("sink", "payload")[writer["payload"]]
        slot = writer["slot"]
        loops.append(f"""    for event in {source} {{
        text_by_sink.entry(&event.{key}).or_default().{slot}.push_str(&event.{value});
    }}
""")
    return (skeleton[:start] + "".join(loops) + skeleton[end:]).encode()


def compile_side(label, files, executable=True):
    crate = out / label
    (crate / "src").mkdir(parents=True)
    for name, data in files.items():
        (crate / name).write_bytes(data)
    target = root / "build" / label
    args = ["--locked", "--offline", "--target-dir", target]
    mir = out / (label + ".mir")
    sp.run(["cargo", "rustc", *args, "--lib", "--", "--emit=mir=" + str(mir)], cwd=crate, check=True)
    body = function(mir.read_text(), "verify_stream_preservation")
    if executable:
        sp.run(["cargo", "build", *args], cwd=crate, check=True)
    return body


def normalize(mir):
    # Retain every type, instruction, successor, cleanup block and return.
    return re.sub(r"^ +debug [A-Za-z0-9_]+ => _[0-9]+;\n", "", mir, flags=re.M)


def events(history):
    return [dict(sink=s, payload=p, seq=i) for i, (s, p) in enumerate(history, 1)]


def replay():
    alphabet = list(product(("x", "y"), ("", "a")))
    histories = [h for n in range(3) for h in product(alphabet, repeat=n)]
    cases = [[events(a), events(b)] for a, b in product(histories, repeat=2)]
    cases.append([[], events([("x", "a")] * 3)])
    wire = "".join(json.dumps(case) + "\n" for case in cases).encode()

    def run(label, data):
        binary = root / "build" / label / "debug/lesscode-core"
        rows = sp.check_output([binary], input=data, timeout=15).splitlines()
        require(len(rows) == data.count(b"\n"), "incomplete public response")
        return [json.loads(row) for row in rows]

    before = run("base", wire)
    require(before == run("base", wire), "unstable baseline")
    after = run("step", wire)
    changed = [i for i in range(len(cases)) if before[i] != after[i]]
    receipt.update(panel_sha256=digest(wire), panel_cases=len(cases)-1,
                   panel_differences=sum(i < len(cases)-1 for i in changed),
                   third_event_differs=before[-1] != after[-1])
    if changed:
        i = min(changed, key=lambda n: sum(map(len, cases[n])))
        data = (json.dumps(cases[i]) + "\n").encode()
        require(run("base", data) == [before[i]] and run("step", data) == [after[i]], "unstable witness")
        receipt.update(witness=cases[i], expected=before[i], actual=after[i])
    return not changed


def check():
    decl = json.loads(Path(declaration).read_bytes())
    base, step = [git("rev-parse", "--verify", decl[key]+"^{commit}").decode().strip()
                  for key in ("base", "branch")]
    receipt.update(base=base, revision=step)
    require(Path(declaration).read_bytes() == git("show", step+":"+declaration), "different declaration")
    files = {}
    for label, rev in (("base", base), ("step", step)):
        files[label] = {}
        for name in ("Cargo.toml", "Cargo.lock", "src/lib.rs", "src/main.rs", module):
            data = git("show", rev+":"+name)
            if label == "step":
                require(data == Path(name).read_bytes(), "worker source mismatch")
            if name != module:
                require(digest(data) == trusted[name], "unrecognized caller or build input")
            files[label][name] = data
    require(digest(files["base"][module]) == "727644d858d6bce601edf004647987c4bf953baf2e0e4db3cb4de948997704f0",
            "different reference")
    receipt["source"] = digest(files["step"][module])
    require(digest(files["step"][module].partition(b"pub fn verify_stream_preservation(")[0]) == trusted["prefix"],
            "unrecognized helpers")
    compile_side("base", files["base"])
    body = compile_side("step", files["step"])
    agrees = replay()
    left = extract((out / "base.mir").read_text(), (root / "control.mir").read_text())
    right = joined(body)
    rebuilt = dict(files["base"])
    rebuilt[module] = render(right)
    reconstructed = compile_side("reconstructed", rebuilt, executable=False)
    receipt["frame_matches"] = normalize(body) == normalize(reconstructed)
    receipt["operands"] = [{k: w[k] for k in ("input","key","payload","slot")} for w in right["writers"]]
    require(receipt["frame_matches"], "unexplained compiler instructions or edges")
    path = out / "grouping.smt2"
    path.write_text(compare(left, right))
    receipt["answer"] = sp.check_output([root / "solver/usr/bin/z3", "-T:10", path], text=True, timeout=15).strip()
    require(receipt["answer"] == "unsat", "grouping comparison did not establish equivalence")
    require(agrees, "public findings changed")
    receipt["passed"] = True


try:
    check()
except (Unsupported, OSError, sp.SubprocessError, ValueError) as exc:
    receipt["reason"] = str(exc)
(out / "receipt.json").write_text(json.dumps(receipt, indent=2)+"\n")
raise SystemExit(0 if receipt["passed"] else 1)
