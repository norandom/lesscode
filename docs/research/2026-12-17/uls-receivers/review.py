import copy, json, subprocess
from pathlib import Path
src = Path("records")
key = json.loads((src / "commands").read_text().splitlines()[1])[3]["ATTEMPT"]
node = "tests/test_itsdangerous/test_serializer.py::TestSerializer::test_fallback_signers[Serializer]"
ref, = [r for r in json.loads((src / "original-dispatch.out").read_bytes()) if r["node"] == node]
worker, = [r for p in src.glob(key + ".gw*") for r in map(json.loads, p.read_text().splitlines()) if r["node"] == node]
assert worker["loads"][-1] == ref["observation"] and ref["test"] == "passed"
calls = worker["loads"][-1]["calls"]
assert calls[0]["method"] == calls[1]["method"] and calls[0]["receiver"] == calls[1]["receiver"]
calls.pop(0)
packet = dict(worker=worker, attempt=key, node=node, test=ref["test"], use=ref["use"],
              names=ref["names"], span=[341, 41, 341, 57], stream=False)
retained = copy.deepcopy(packet)
calls[0]["instance"] = 0
result = subprocess.check_output(["probe/target/debug/binding"], input=json.dumps([retained, packet]).encode(), timeout=20)
print(result.decode(), end="")
assert all(r.get("gap") and r["test"] == "passed" for r in json.loads(result))
