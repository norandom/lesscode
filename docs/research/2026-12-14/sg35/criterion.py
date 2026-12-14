"""Fresh criterion for the frozen SG34 grouping comparison in a step worker."""
import hashlib
import json
from pathlib import Path
import subprocess as sp
import tempfile

from compare import compare
from inspect_mir import Unsupported, function, require
from vectors import closures, extract
from writers import joined

root = Path("/trial")
repo = root/"src"
evidence = root/"results/sg35"
out = Path(tempfile.mkdtemp(prefix="proof-",dir=evidence))
files = ("Cargo.toml","Cargo.lock","src/lib.rs","src/main.rs","src/stream_monitor.rs")
module = files[-1]
declaration = ".kiro/specs/streams/step.json"
inputs = json.loads((root/"trusted.json").read_text())
receipt = {"sources":{},"mir":{},"cwd":str(Path.cwd())}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def git(*args):
    return sp.check_output(["git","-C",repo,*args])


def criterion():
    decl = json.loads(Path(declaration).read_bytes())
    # Resolve both refs once. Use immutable commit IDs for all later reads.
    base,step = [git("rev-parse","--verify",decl[key]+"^{commit}").decode().strip()
                 for key in ("base","branch")]
    receipt.update(base=base,revision=step)
    require(Path(declaration).read_bytes()==git("show",step+":"+declaration),"worker declaration differs from revision")
    models = {}
    for side,revision in [("base",base),("step",step)]:
        crate = out/side
        (crate/"src").mkdir(parents=True)
        hashes = {}
        for file in files:
            data = git("show",revision+":"+file)
            if side=="step":
                require(Path(file).read_bytes()==data,"worker differs from revision: "+file)
            if file!=module:
                require(digest(data)==inputs[file],"unrecognized build input: "+file)
            else:
                prefix,marker,_ = data.partition(b"pub fn verify_stream_preservation(")
                require(marker and digest(prefix)==inputs["prefix"],"unrecognized module declarations or helpers")
            (crate/file).write_bytes(data)
            hashes[file]=digest(data)
        receipt["sources"][side]=hashes
        mir = out/(side+".mir")
        # A fresh unique output argument forces a new rustc invocation, even
        # when the locked dependency build is shared across criterion calls.
        sp.run(["cargo","rustc","--locked","--offline","--target-dir",root/"proof-target",
                "--lib","--","--emit=mir="+str(mir)],cwd=crate,check=True)
        full = mir.read_text()
        body = function(full,"verify_stream_preservation")
        slice_text = "\n\n".join([body,*closures(full)])+"\n"
        receipt["mir"][side]={"full":digest(mir.read_bytes()),"slice":digest(slice_text.encode())}
        mir.write_text(slice_text)
        models[side]=extract(slice_text,(root/"control.mir").read_text()) if side=="base" else joined(body)
    query=compare(models["base"],models["step"]).encode()
    path=out/"grouping.smt2"
    path.write_bytes(query)
    receipt["query_sha256"]=digest(query)
    answer=sp.check_output([root/"solver/usr/bin/z3","-T:10",path],text=True).strip()
    receipt["answer"]=answer
    require(answer=="unsat","solver returned "+answer)


try:
    criterion()
except (Unsupported,OSError,sp.SubprocessError,ValueError) as exc:
    receipt.update(passed=False,reason=str(exc))
else:
    receipt["passed"]=True
(out/"receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
raise SystemExit(0 if receipt["passed"] else 1)
