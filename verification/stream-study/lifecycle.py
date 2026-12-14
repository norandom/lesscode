"""Exercise the released CLI on an isolated native stream-monitor specimen."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

from native import HERE,ROOT,OUT,WIN,EXT,compile_stream,fetch,output,run,save,stream_crate

target,digest=("x86_64-pc-windows-msvc.zip","81798183cd51b009ba8e4b8de6d284414e4179cfccc3f6ac8e5945247c9e2403") if WIN else (
    "x86_64-apple-darwin.tar.gz","9cbba1cd74578141d7296deec0a75c35893b90f679f9f66f9adc02a11816c4aa")
package=ROOT/target
fetch("https://github.com/norandom/lesscode/releases/download/v2.5.1/lesscode-core-"+target,package,digest)
installed=ROOT/"release"
installed.mkdir()
if WIN:
    with zipfile.ZipFile(package) as archive:
        archive.extractall(installed)
else:
    run(["cmake","-E","tar","xzf",package],installed)
core,=installed.rglob("lesscode-core"+EXT)
specimen=ROOT/"lifecycle"
stream_crate(specimen)
spec=specimen/".kiro/specs/streams"
def git(*args):
    return output(["git",*args],specimen)
def log(name,args,want=0,cwd=specimen):
    with (OUT/name).open("wb") as fd:
        proc=subprocess.run([str(x) for x in args],cwd=cwd,stdout=fd,stderr=subprocess.STDOUT,timeout=900)
    if proc.returncode!=want:
        raise RuntimeError(f"{name}: expected {want}, got {proc.returncode}\n"+(OUT/name).read_text(errors="replace")[-3500:])
def commit(message):
    git("add","-A")
    git("commit","-qm",message)
def sha(path):
    return hashlib.sha256(path.read_text().encode()).hexdigest()

git("init","-q","-b","main")
git("config","user.name","Research CI")
git("config","user.email","research@localhost")
git("config","core.autocrlf","false")
(specimen/".gitignore").write_text("/target/\n/baseline\n/baseline.exe\n")
commit("baseline")
compile_stream(specimen,"baseline")
decl=json.loads((HERE/"step.json").read_text())
decl["criteria"][0]["command"]=[sys.executable,str(HERE/"criterion.py")]
config=dict(language="rust",source_root=str(specimen),files=decl["scope"],
            functions={"src/lib.rs":[],"src/main.rs":[],"src/stream_monitor.rs":["verify_stream_preservation"]},
            test_paths=["tests/"],test=decl["test"],**decl["run"])
(ROOT/"config.json").write_text(json.dumps(config))
log("plan.log",[core,"step","plan","--config",ROOT/"config.json","--work",ROOT/"plan-work","--out",OUT/"plan.json"])
assert not json.loads((OUT/"plan.json").read_text())["incomplete"]
git("switch","-qc","step/streams")
spec.mkdir(parents=True)
(spec/"step.json").write_text(json.dumps(decl))
commit("declare")
with (specimen/"tests/stream_monitor.rs").open("ab") as f:
    f.write((HERE/"pin.rs").read_bytes())
commit("pin")
run([sys.executable,HERE/"refactor.py"],specimen)
module=specimen/"src/stream_monitor.rs"
clean=module.read_text()
pins={str(path):sha(specimen/path) for path in ("src/main.rs","src/lib.rs","Cargo.toml","Cargo.lock")}
pins["candidate"]=sha(module)
module.write_text(clean.replace(".1.push_str(&event.payload)",".1.insert_str(0, &event.payload)"))
pins["adverse"]=sha(module)
assert pins["adverse"]!=pins["candidate"]
(ROOT/"lifecycle-pins.json").write_text(json.dumps(pins))
commit("adverse")
log("adverse-proof.log",[sys.executable,HERE/"criterion.py","adverse"],1)
assert (OUT/"lifecycle-adverse-proof.json").is_file()
for arm,want in (("adverse",1),("candidate",0)):
    if arm=="candidate":
        module.write_text(clean)
        commit("repair")
    log(arm+".check",[core,"step","check","--repo",specimen,"--declaration",".kiro/specs/streams/step.json","--work",ROOT/("check-"+arm)],want)
    shutil.copy(spec/"verdict.json",OUT/(arm+"-verdict.json"))
verdict=json.loads((OUT/"candidate-verdict.json").read_text())
assert verdict["result"]=="accepted" and verdict["size"]["tokens"]==[1222,1109]
log("record.log",[core,"step","record","--repo",specimen,"--declaration",".kiro/specs/streams/step.json"])
shutil.copy(spec/"evidence.json",OUT/"candidate-evidence.json")
commit("record")
guard=[core,"step","guard","--repo",specimen,"--branch","step/streams","--revision","HEAD"]
log("guard.log",guard)
with module.open("a") as f:
    f.write("// stale revision control\n")
commit("stale")
log("stale-guard.log",guard,1)
save("lifecycle-result.json",dict(version=output([core,"--version"]),tokens=verdict["size"]["tokens"],steps=["plan","refuse","repair","record","guard","reject_stale"]))
