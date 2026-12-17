"""One trial, fresh processes. Stop a dependent stage on failure."""
import json
from pathlib import Path
import shutil
import subprocess
import time

logs = Path("runs")
logs.mkdir()
js, ts = "javascript", "typescript"
pack = "source/native/packs/javascript.json"


def run(key, args, folder=".", limit=20):
    start = time.time()
    with (logs / (key + ".out")).open("xb") as out, (logs / (key + ".err")).open("xb") as err:
        code = subprocess.run(["timeout", "-k", "2", str(limit), *args], cwd=folder, stdout=out, stderr=err).returncode
    with (logs / "calls").open("a") as log:
        print(json.dumps([key, code, start, time.time(), args, folder]), file=log)
    print(key, code, flush=True)
    assert code not in {124, 137}
    return code


def cli(key, op, lang, *args, tool="core"):
    return run(key, ["tools/" + tool, "deconvolute", op, "--lang", lang, *args])


assert cli("absent", "admit-pack", js, "--pack", pack, tool="prior") != 0
assert cli("mismatch", "admit-pack", ts, "--pack", pack) == 1
assert cli("admit", "admit-pack", js, "--pack", pack, "--controls", "/kit/controls.json", "--source-root", "corpus/js") == 0
for label, tool in [("prior", "prior"), ("first", "core"), ("second", "core")]:
    for stage, name, _, args in json.loads(Path("out/plan.json").read_text()):
        if stage == "A2":
            run(label + "-" + name, ["tools/" + tool, *args[1:]])

shutil.copyfile("frozen/base/src/bin/uuid", "controls/unknown")
for key, lang, path in [
    ("alias", "js", "corpus/js/src/version.js"), ("plain-js", js, "controls/plain.js"),
    ("plain-ts", ts, "controls/plain.ts"), ("conflict", js, "controls/plain.ts"),
    ("typed-js", js, "controls/api.d.ts"), ("typed-ts", ts, "controls/api.d.ts"),
    ("jsx-js", js, "controls/view.jsx"), ("jsx-ts", ts, "controls/view.jsx"),
    ("bad", js, "controls/bad.ts"), ("module", js, "controls/mixed/read.js"),
    ("commonjs", js, "controls/mixed/nested/read.js"), ("unknown", js, "controls/unknown"),
    ("bin", js, "frozen/base/src/bin/uuid"), ("dynamic", js, "frozen/variants/equivalent")]:
    cli(key, "analyze", lang, "--source", path)
cli("bin-scope", "measure-scope", js, "--root", "frozen/base", "--file", "src/bin/uuid")
cli("bad-scope", "measure-scope", js, "--root", "controls", "--file", "plain.js", "--file", "bad.ts")
cli("bin-mut", "mutate", js, "--source", "frozen/base/src/bin/uuid", "--out-dir", "runs/entry")
bridge = "import {describe,test} from 'node:test'; Object.assign(globalThis,{describe,test}); await import('./test/unit/version.test.js')"


def suite(key, source=None, mutant=None):
    folder = Path("projects", key)
    shutil.copytree("corpus/js", folder)
    if source:
        shutil.copyfile(mutant, folder / "src" / (source + ".js"))
    return run(key, ["/trial/tools/node", "--input-type=module", "-e", bridge], str(folder), 15)


assert suite("baseline") == 0
for stem in ["version", "validate"]:
    source = "corpus/js/src/" + stem + ".js"
    assert cli(stem, "mutate", js, "--source", source, "--out-dir", "runs/" + stem, "--limit", "12", "--seed", "236") == 0
    receipt = json.loads((logs / (stem + ".out")).read_text())
    for i, record in enumerate(receipt["mutants"]):
        label = stem + str(i)
        file = str(logs / stem / record["file"])
        assert cli("parse-" + label, "analyze", js, "--source", file) == 0
        suite(label, stem, file)
assert suite("restored") == 0
