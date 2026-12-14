"""One serial, trusted invoker. Only the pinned SG38 reply pair is eligible."""
import hashlib
import json
from pathlib import Path
import subprocess as sp
import uuid

root = Path("/trial")
old = root / "sg38"
out = root / "results/sg39"
current = root / "selection.json"
spec = ".kiro/specs/replies/"
ledger = ".kiro/steps/ledger.jsonl"
plan = json.loads((old / "current.json").read_bytes())
pins = {k: plan[k] for k in ("base", "revision", "plan", "declaration")}
reference = old / "repeat"
required = set(json.loads((reference / "manifest.json").read_bytes())["files"])


class Refused(Exception):
    pass


def require(ok, reason):
    if not ok:
        raise Refused(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return (json.dumps(obj, sort_keys=True, separators=(",", ":")) + "\n").encode()


def git(repo, *args):
    return sp.check_output(["git", *args], cwd=repo).decode().strip()


def select(state):
    temp = current.with_suffix(".tmp")
    temp.write_bytes(encode(state))
    temp.replace(current)


def begin(repo):
    state = dict(pins, attempt=uuid.uuid4().hex)
    select(state)
    check_inputs(repo, "HEAD")
    return state


def check_inputs(repo, revision):
    require(git(repo, "rev-parse", revision) == pins["revision"], "candidate")
    require(git(repo, "rev-parse", "main") == pins["base"], "base")
    require(sha((old / "plan.json").read_bytes()) == pins["plan"], "plan")
    decl = sp.check_output(["git", "show", revision + ":" + spec + "step.json"], cwd=repo)
    require(sha(decl) == pins["declaration"], "declaration")


def verify_outputs(raw, verdict, binaries):
    # The frozen, audited outputs are an oracle only for this exact specimen.
    require(set(raw) == required, "inventory")
    for name in sorted(required - {"receipt.json"}):
        require(raw[name] == (reference / name).read_bytes(), name)
    receipt = json.loads(raw["receipt.json"])
    expected = json.loads((reference / "receipt.json").read_bytes())
    for side in ("base", "step"):
        expected[side + "_binary"] = sha((binaries / (side + ".exe")).read_bytes())
    require(encode(receipt) == encode(expected), "receipt")
    require(verdict == (old / "repeat.native.json").read_bytes(), "native verdict")


def manifest(state, files):
    return encode(dict(state, files={k: [len(v), sha(v)] for k, v in files.items()}))


def seal(state, raw, native, proof, replay):
    verify_outputs(raw, native, proof)
    require(replay == (old / "baseline-repeat.jsonl").read_bytes(), "baseline replay")
    files = dict(raw)
    for name in ("receipt.json", "evidence.json"):
        files[name] = encode(dict(json.loads(raw[name]), attempt=state["attempt"]))
    files["baseline.jsonl"] = replay
    files["tools.sha256"] = (old / "tools.sha256").read_bytes()
    files["manifest.json"] = manifest(state, files)
    binding = dict(state, manifest=sha(files["manifest.json"]))
    files["verdict.json"] = encode(dict(json.loads(native), binding=binding))
    require(current.read_bytes() == encode(state), "superseded")
    select(dict(binding, verdict=sha(files["verdict.json"])))
    return files
