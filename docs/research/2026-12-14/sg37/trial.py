"""Recheck the original unprotected history, changing only the declaration."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess as sp

root = Path("/trial")
repo = root / "specimen"
out = root / "results/sg37"
out.mkdir()
proofs = root / "proofs"
proofs.mkdir()
module = Path("src/stream_monitor.rs")
spec = Path(".kiro/specs/streams")
decl = spec / "step.json"


def git(*args):
    return sp.check_output(["git", "-C", repo, *args])


def commit(message, *paths):
    git("add", "--", *paths)
    git("commit", "-qm", message)


def read(path):
    return json.loads(path.read_bytes())


def execute(label, args, expected):
    with (out / (label+".log")).open("wb") as fd:
        status = sp.run(args, cwd=repo, stdout=fd, stderr=sp.STDOUT, timeout=900).returncode
    assert status == expected, (label, status)


def evaluate(label, passed, cli=False):
    before = set(proofs.iterdir())
    args = ["core","step","check","--repo",repo,"--declaration",decl,"--work",root/("check-"+label)] if cli else command
    execute(label, args, 0 if passed else 1)
    path, = set(proofs.iterdir()) - before
    result = read(path / "receipt.json")
    assert result["passed"] == passed and result["revision"] == git("rev-parse","HEAD").decode().strip()
    if cli:
        for name in ("verdict","evidence"):
            shutil.copy(repo/spec/(name+".json"), out/(label+"."+name+".json"))
        verdict = read(out/(label+".verdict.json"))
        assert verdict["revision"] == result["revision"] and verdict["base"] == result["base"]
        assert verdict["hashes"]["tests"] == old["hashes"]["tests"]
        assert len(verdict["checks"]) == 8 and all(c["result"]=="pass" for c in verdict["checks"][:-1])
        assert verdict["checks"][-1]["name"] == "evidence for criteria"
        assert verdict["result"] == ("accepted" if passed else "refused")
    dest = out / label
    dest.mkdir()
    for name in ("receipt.json","grouping.smt2"):
        if (path/name).exists():
            shutil.copy(path/name,dest/name)
    for name in ("base","step","reconstructed"):
        from inspect_mir import function
        body = function((path/(name+".mir")).read_text(),"verify_stream_preservation")
        (dest/(name+".mir")).write_text(body+"\n")
    print(label, result.get("frame_matches"), result.get("answer"), result["panel_differences"],flush=True)
    return result


sp.run(["git","clone","-q",root/"sg36/specimen.bundle",repo],check=True)
git("config","user.name","Research")
git("config","user.email","research@localhost")
git("branch","main","origin/main")
old = read(root/"sg36/clear-findings.ordinary.verdict.json")
git("switch","-qC","step/streams",old["revision"])
history = read(root/"sg36/results.json")
sources = {}
for revision in git("rev-list","HEAD").decode().splitlines():
    source = git("show",revision+":"+str(module))
    for label,record in history.items():
        if hashlib.sha256(source).hexdigest()==record["source"]:
            sources[label] = source.decode()
assert set(sources)==set(history)
clean = sources["clean"]
(root/"template.rs").write_text(clean)
pins = {f:hashlib.sha256((root/f).read_bytes()).hexdigest() for f in
        ("template.rs","criterion.py","control.mir","trusted.json","vectors.py","writers.py","inspect_mir.py","compare.py")}
launcher = ("import hashlib,json,pathlib,subprocess,sys; p=pathlib.Path('/trial'); "
            "ok=all(hashlib.sha256((p/k).read_bytes()).hexdigest()==v for k,v in json.loads(sys.argv[1]).items()); "
            "sys.exit(subprocess.call([sys.executable,'-B',str(p/'criterion.py')]) if ok else 1)")
command = ["python3","-B","-c",launcher,json.dumps(pins,sort_keys=True)]
d = read(repo/decl)
d["criteria"] = [{"id":"reconstructed-stream-and-public-replay","command":command}]
(repo/decl).write_text(json.dumps(d,indent=2)+"\n")
commit("replace grouping-only criterion",decl)
assert git("diff","--name-only",old["revision"],"HEAD").decode().strip()==str(decl)
bad = evaluate("clear-findings", False, cli=True)
assert bad["panel_differences"]==314 and not bad["frame_matches"] and "answer" not in bad

first = clean.index("    for event in baseline {")
second = clean.index("    for event in candidate {")
last = clean.index("    for (sink, (base_text, cand_text))")
sources["reordered"] = clean[:first]+clean[second:last]+clean[first:second]+clean[last:]
sources["wrong-slot"] = clean.replace(".1.push_str(", ".0.push_str(")
sources["third-event"] = clean.replace("    divergences\n}", "    if candidate.len() == 3 { divergences.clear(); }\n    divergences\n}")
for name in ("omit-key","third-event","wrong-slot","renamed","reordered","clean"):
    (repo/module).write_text(sources[name])
    commit(name,module)
    good = name in ("renamed","reordered","clean")
    result = evaluate(name, good, cli=name=="clean")
    if good:
        assert result["answer"]=="unsat" and result["panel_differences"]==0 and not result["third_event_differs"]
    elif name=="wrong-slot":
        assert result["answer"]=="sat" and result["panel_differences"]>0
    else:
        assert not result["frame_matches"] and "answer" not in result
        assert result["panel_differences"]==(56 if name=="omit-key" else 0)
        if name=="third-event":
            assert result["third_event_differs"]
execute("record",["core","step","record","--repo",repo,"--declaration",decl],0)
commit("record clean repair",spec,".kiro/steps/ledger.jsonl")
execute("guard",["core","step","guard","--repo",repo,"--branch","step/streams","--revision","HEAD"],0)
git("bundle","create",out/"specimen.bundle","--all")
git("bundle","verify",out/"specimen.bundle")
