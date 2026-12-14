"""Reply-specific producer and external model validator. No selection writes."""
from pathlib import Path
import shutil
import sys
from bind import check_inputs, encode, old, out, pins, require, required, root
from check import collect, launch, repo
from validate import verify_outputs


def request():
    files = sorted(required | {"baseline.jsonl", "tools.sha256", "verdict.json"})
    cmd = ["python3", "-B", "reply.py"]
    (root / "request.json").write_bytes(encode(dict(
        pins=pins, files=files, receipts=["receipt.json", "evidence.json"],
        produce=cmd + ["produce"], validate=cmd + ["validate"])))


def produce(dest):
    if dest.name == "invalid":
        shutil.copytree(out / "selected/raw", dest / "raw")
        shutil.copy(out / "selected/proof", dest)
        (dest / "raw/solver.out").write_bytes(b"sat\n")
        return
    check_inputs(repo, "HEAD")
    status, created = launch(dest.name, dest)
    check_inputs(repo, "HEAD")
    (dest / "status").write_text(str(status))
    if status:
        require(status == 1 and not created, "unexpected failed check")
        raise SystemExit(1)
    raw, native, proof, baseline = collect(dest, created)
    (dest / "proof").write_text(proof.name)
    raw["verdict.json"] = native
    raw["baseline.jsonl"] = baseline
    raw["tools.sha256"] = (old / "tools.sha256").read_bytes()
    (dest / "raw").mkdir()
    for name, data in raw.items():
        (dest / "raw" / name).write_bytes(data)


def validate(dest):
    proof = root / "proofs" / (dest / "proof").read_text()
    raw = {p.name: p.read_bytes() for p in (dest / "raw").iterdir()}
    require(raw.pop("tools.sha256") == (old / "tools.sha256").read_bytes(), "tools")
    native = raw.pop("verdict.json")
    baseline = raw.pop("baseline.jsonl")
    verify_outputs(raw, native, proof, baseline)
    check_inputs(repo, "HEAD")
    if dest.name == "selected":
        (out / "latest-proof").write_text(proof.name)


if sys.argv[1] == "request":
    request()
else:
    {"produce": produce, "validate": validate}[sys.argv[1]](Path(sys.argv[2]))
