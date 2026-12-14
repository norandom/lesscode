"""Run released commands in isolated copies of the same accepted candidate."""
from pathlib import Path
import shutil
import subprocess as sp
from campaign import repo, out, spec, decl, module, root, git, commit, save, read, run
from protect import digest

ledger=Path(".kiro/steps/ledger.jsonl")
current=read(out/"current.json")
first=out/"protected-repair"
second=out/"repeat"


def selected(folder):
    # Independent archival comparison. No check result is changed by this function.
    path=folder/"manifest.json"
    if not path.is_file() or digest(path)!=current["manifest"]:
        return False
    manifest=read(path)
    if any(manifest[k]!=current[k] for k in manifest if k!="files"):
        return False
    for name,pair in manifest["files"].items():
        file=folder/name
        if not file.is_file() or [file.stat().st_size,digest(file)]!=pair:
            return False
    return True


def command(phase,copy):
    args=["core","step",phase,"--repo",copy]
    if phase=="record":
        return args+["--declaration",decl]
    return args+["--branch","step/replies","--revision","HEAD"]


def trial(name):
    copy=root/("case-"+name)
    def local(*args):
        return sp.check_output(["git",*args],cwd=copy).decode().strip()
    sp.run(["git","clone","-q","--no-local",repo,copy],check=True)
    local("config","user.name","Research")
    local("config","user.email","study@localhost")
    local("branch","main","origin/main")
    assert local("rev-parse","HEAD")==current["revision"]
    folder=copy/spec
    shutil.copytree(first if name=="previous" else second,folder,dirs_exist_ok=True)
    shutil.copy(out/"repeat.native.json",folder/"verdict.json")
    if name=="missing":
        (folder/"evidence.json").unlink()
    if name=="altered":
        e=read(folder/"evidence.json")
        e["criteria"][0].update(passed=False,exit_code=1)
        save(folder/"evidence.json",e)
    if name=="missing-query":
        (folder/"query.smt2").unlink()
    if name=="altered-answer":
        (folder/"solver.out").write_text("sat\n")
    if name=="missing-verdict":
        (folder/"verdict.json").unlink()
    if name=="moved-source":
        with (copy/module).open("a") as f:
            f.write("\n// changed after checking\n")
        local("commit","-qm","change source",module)
    if name=="moved-base":
        local("branch","-f","main","HEAD^")
    bound=selected(folder)
    status=run(name+".record",command("record",copy))
    written=(copy/ledger).is_file()
    assert written==(status==0)
    if not written:
        # Keep guard independent of a prior refusal. Supply the valid control's ledger.
        (copy/ledger).parent.mkdir(exist_ok=True,parents=True)
        shutil.copy(out/"control.ledger",copy/ledger)
    if name=="control":
        shutil.copy(copy/ledger,out/"control.ledger")
    local("add",spec,ledger)
    local("commit","-qm",name)
    head=local("rev-parse","HEAD")
    result=run(name+".guard",command("guard",copy))
    git("fetch","-q",str(copy),"HEAD:refs/heads/cases/"+name)
    return dict(artifacts_match=bound,record=status,guard=result,commit=head,
                base=local("rev-parse","main"),appended=written)


assert git("rev-parse","HEAD")==current["revision"]
assert selected(second) and not selected(first)
assert read(first/"receipt.json")["revision"]==read(second/"receipt.json")["revision"]
assert read(first/"manifest.json")["attempt"]!=current["attempt"]
results={}
for name in ("control","missing","altered","missing-query","altered-answer","previous",
             "missing-verdict","moved-source","moved-base"):
    results[name]=trial(name)
    print(name,results[name],flush=True)
    save(out/"challenges.json",results)
assert run("record",command("record",repo))==0
commit("record pinned repair with released outputs",spec,ledger)
assert run("final-guard",command("guard",repo))==0
git("bundle","create",out/"specimen.bundle","--all")
git("bundle","verify",out/"specimen.bundle")
