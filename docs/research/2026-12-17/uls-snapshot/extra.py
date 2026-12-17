"""Review a clean v8 slice, isolate conflicts, then challenge the snapshot."""
import json
from pathlib import Path
import shutil
import subprocess
import time

logs = Path("extra")
logs.mkdir()
cli = ["/trial/tools/core", "deconvolute"]


def run(key, args, **env):
    start = time.time()
    p = subprocess.run(["/usr/bin/timeout", "25", *cli, *args], env=dict(PATH="/unavailable", **env), capture_output=True)
    (logs / (key + ".out")).write_bytes(p.stdout)
    (logs / (key + ".err")).write_bytes(p.stderr)
    with (logs / "log").open("a") as out:
        print(json.dumps([key, p.returncode, start, time.time(), args, env]), file=out)
    print(key, p.returncode, flush=True)
    assert p.returncode in (0, 1, 3)
    return json.loads(p.stdout) if p.stdout else {}


def review(key, folder):
    return run(key, ["review-javascript", "--root", str(folder)])


v8 = Path("reviewed")
shutil.copytree("corpus/js", v8)
(v8 / "other").mkdir()
shutil.copyfile(v8 / "src/validate.js", v8 / "other/validate.js")
key = review("inventory", v8)["snapshot"]
review("repeat", v8)
env = dict(TRIAL_ROOT=str(v8), TRIAL_SNAPSHOT=key)
scope = ["measure-scope", "--lang", "js", "--root", "reviewed/src"]
for path in sorted((v8 / "src").glob("*.js")):
    scope.extend(["--file", path.name])
analyze = ["analyze", "--lang", "js", "--source", "reviewed/src/version.js"]
mutate = ["mutate", *analyze[1:], "--out-dir", "extra/generated", "--limit", "3", "--seed", "237"]
run("measure", scope, **env)
run("analysis", analyze, **env)
run("mutations", mutate, **env)
run("missing", analyze, TRIAL_SNAPSHOT=key)
manifest = v8 / "package.json"
original = manifest.read_bytes()
manifest.write_bytes(original + b"\n")
run("changed", analyze, **env)
run("changed-scope", scope, **env)
run("changed-mut", [*mutate[:6], "extra/stale", *mutate[7:]], **env)
manifest.write_bytes(original)
nested = v8 / "src/package.json"
nested.write_text('{"type":"commonjs"}')
run("inserted", scope, **env)
run("fresh-conflict", scope, TRIAL_ROOT=str(v8), TRIAL_SNAPSHOT=review("new", v8)["snapshot"])
nested.unlink()
run("restored", scope, **env)
review("real", "arms/base")
deep = "controls/mixed/nested/deep/read.js"
run("nested-mutation", ["mutate", "--lang", "js", "--source", deep, "--out-dir", "extra/rejected"])
for key, phrase in [("named", "{a}"), ("namespace", "* as a")]:
    p = logs / (key + ".js")
    p.write_text("import " + phrase + " from './other.js';\n")
    run(key, [*analyze[:-1], str(p)])
crowd = Path("crowd")
crowd.mkdir()
for i in range(257):
    (crowd / str(i)).touch()
review("limit", crowd)
