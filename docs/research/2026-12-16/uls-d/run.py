"""Run once per stage in a fresh offline trial. Each command has separate raw logs."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

root = Path.cwd()
node = str(root / "tools/node")
stage = sys.argv[1]
record = root / "runs" / stage
record.mkdir(parents=True)
env = dict(os.environ, HOME="/trial", LC_ALL="C.UTF-8", TZ="UTC", NO_COLOR="1")
cases = [["v5", name, ns] for name, ns in
         [("example.com", "DNS"), ("café", "URL"), (" example.com ", "DNS"), ("example.com", " DNS ")]]
launcher = "dist/esm/bin/uuid"
receiver = "dist/esm/uuid-bin.js"


def run(key, directory, args, trace=False, isolated=False):
    settings = env.copy()
    if trace:
        settings.update(TRACE=str(record / (key + ".events")), ISOLATE=str(int(isolated)))
    start = time.time()
    with (record / (key + ".stdout")).open("xb") as out, (record / (key + ".stderr")).open("xb") as err:
        code = subprocess.run(["timeout", "-k", "5", "60", *args], cwd=directory,
                              env=settings, stdout=out, stderr=err).returncode
    with (record / "log").open("a") as log:
        print(json.dumps([key, code, start, time.time(), str(directory), args, trace, isolated]), file=log)
    print(key, code, flush=True)
    return code


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build():
    for arm in ["base", "equivalent", "fault", "repair"]:
        path = root / "arms" / arm
        shutil.copytree("frozen/base", path)
        source = path / "src/bin/uuid"
        if arm != "base":
            shutil.copyfile("frozen/variants/" + ("fault" if arm == "repair" else arm), source)
        if arm == "repair":
            assert digest(source) == digest(Path("frozen/variants/fault"))
            shutil.copyfile("frozen/base/src/bin/uuid", source)
        assert not (path / "dist").exists()
        rc = run(arm, path, [node, "/trial/tools/node_modules/typescript/bin/tsc",
                 "-p", "tsconfig.esm.json", "--typeRoots", "/trial/tools/node_modules/@types", "--noEmitOnError"])
        if rc:
            raise SystemExit(rc)
        shutil.copytree(path / "src/bin", path / "dist/esm/bin")
        all_files = sorted(f for f in path.rglob("*") if f.is_file())
        manifest = {str(f.relative_to(path)): digest(f) for f in all_files}
        (record / (arm + ".json")).write_text(json.dumps(manifest, indent=2) + "\n")


def components(arm, path):
    run("syntax", path, [node, "--check", launcher])
    run("suite", path, [node, "--test", "dist/esm/test/v35.test.js"])
    for i, args in enumerate(cases):
        if i < 2:
            run("stub" + str(i), path, [node, "--import", "/kit/probe.mjs", launcher, *args], True, True)
        run("direct" + str(i), path, [node, receiver, *args])


def integrated(path):
    for i, args in enumerate(cases):
        for label in ["plain", "trace", "repeat", "again"]:
            traced = label in {"trace", "again"}
            hooks = ["--import", "/kit/probe.mjs"] if traced else []
            run(label + str(i), path, [node, *hooks, launcher, *args], traced)


def native():
    for group, key, _, args in json.loads(Path("out/plan.json").read_text()):
        if group == "A2" and key.endswith(("-0", "-scope", "-discover")):
            run(key, root, args)
    cmd = ["bin/core", "deconvolute", "measure-scope", "--root", "frozen/base"]
    run("launcher", root, cmd + ["--lang", "javascript", "--file", "src/bin/uuid"])
    files = sorted(Path("frozen/base/src").glob("*.ts"))
    for name in ["all", "node"]:
        selected = [str(f.relative_to("frozen/base")) for f in files if name == "all" or
                    (f.name != "index.ts" and "-browser" not in f.name)]
        run(name, root, cmd + ["--lang", "typescript"] + [a for f in selected for a in ("--file", f)])


if stage == "build":
    build()
elif stage == "native":
    native()
elif stage == "missing":
    path = root / "arms/missing"
    shutil.copytree("arms/base", path)
    (path / receiver).rename(path / (receiver + ".withheld"))
    run("suite", path, [node, "--test", "dist/esm/test/v35.test.js"])
    run("stub0", path, [node, "--check", launcher])
    run("plain0", path, [node, launcher, *cases[0]])
else:
    action, arm = stage.split("-")
    path = root / "arms" / arm
    if action == "parts":
        components(arm, path)
    elif action == "pair":
        integrated(path)
    else:
        raise ValueError(stage)
