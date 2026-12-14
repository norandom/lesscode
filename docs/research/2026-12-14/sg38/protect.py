"""Pin the minimized example, then collect two independent checks of identical source."""
import hashlib
import shutil
import uuid
from campaign import (repo, out, spec, root, git, commit, save, read, apply, run, check)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def attempt(name, expected):
    for filename in ("verdict.json","evidence.json"):
        path=repo/spec/filename
        assert not git("ls-files",spec/filename)
        path.unlink(missing_ok=True)
    identity=dict(attempt=uuid.uuid4().hex, revision=git("rev-parse","HEAD"),
                  base=git("rev-parse","main"), plan=digest(out/"plan.json"),
                  declaration=digest(out/"step.json"))
    save(out/(name+".selection.json"),identity)
    save(out/"current.json",identity)
    assert check(name,True)==expected
    if expected:
        return
    folder=out/name
    shutil.copy(repo/spec/"evidence.json",folder/"evidence.json")
    shutil.copy(repo/spec/"verdict.json",out/(name+".native.json"))
    files={p.name:[p.stat().st_size,digest(p)] for p in sorted(folder.iterdir())}
    save(folder/"manifest.json",dict(**identity,files=files))
    save(out/"current.json",dict(**identity,manifest=digest(folder/"manifest.json")))


if __name__=="__main__":
    assert read(out/"guard/receipt.json")["minimal"]["word"]==[6,0]
    apply("original")
    tests="tests/repair.rs"
    with (repo/tests).open("ab") as f:
        f.write((root/"regression.rs").read_bytes())
    commit("pin the Other then complete counterexample",tests)
    args=["cargo","nextest","run","--locked","--offline","--test","repair"]
    assert run("pin-original",args)==0
    apply("guard")
    assert run("pin-guard",args)==100
    attempt("protected-guard",1)
    apply("repair")
    assert run("pin-repair",args)==0
    metrics=["core","deconvolute","measure-scope","--lang","rust","--root","."]
    for path in read(out/"step.json")["scope"]:
        metrics.extend(["--file",path])
    assert run("repair-metrics",metrics)==0
    attempt("protected-repair",0)
    attempt("repeat",0)
