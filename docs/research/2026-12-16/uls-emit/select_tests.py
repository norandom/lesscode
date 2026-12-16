"""Check compiler output against independent source names before invoking Node."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys

log = Path(os.environ["WATCH"])
expected = ["dist/" + str(p.with_suffix(".js")) for p in sorted(Path("src/test").glob("*.test.ts"))]
record = json.loads(Path("dist/.emit.json").read_bytes())
receipt = {"build": record["id"], "expected": expected, "seen": {}}


def save(result):
    receipt["result"] = result
    (log / "preflight.json").write_text(json.dumps(receipt))
    if result != "matched":
        print(result, file=sys.stderr)
        sys.exit(2)


if record["cwd"] != os.getcwd() or not expected:
    save("Invalid build context")
for name in expected:
    if name not in record["tests"]:
        save("No fresh emit " + name)
    if not Path(name).is_file():
        save("Missing output " + name)
    digest = hashlib.sha256(Path(name).read_bytes()).hexdigest()
    receipt["seen"][name] = digest
    if digest != record["tests"][name]:
        save("Changed output " + name)
if set(expected) != set(record["tests"]):
    save("Unexpected test emit")
save("matched")
# Study-only intervention between successful preflight and Node.
if sys.argv[1] == "late":
    shutil.copyfile("dist/src/test/v4.test.js", "dist/src/test/failure.test.js")
os.execv("/trial/tools/node", ["node", "--test", *expected])
