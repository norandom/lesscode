"""Wrap the SG12 outputs in an externally registered manifest for SG13."""
import datetime
import json
import os
import subprocess as sp
from pathlib import Path

from policy import (DECL, FILES, LEDGER, PLAN, PROOF, SPEC, VERDICT, digest,
                    encode, paths)

ROOT = Path("/trial")
OUT = ROOT / "transfer"
RECORD = ["core", "step", "record", "--declaration", str(DECL)]


def git(*args, data=None):
    return sp.check_output(["git", *args], input=data).decode().strip()


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def file_hash(path):
    return digest(path.read_bytes()) if path.exists() else "absent"


def record(policy, *args, expected=0, reason="recorded"):
    before = file_hash(LEDGER)
    run = sp.run(RECORD + list(args), capture_output=True, text=True,
                 env=dict(os.environ, SG13_POLICY=str(policy)))
    after = file_hash(LEDGER)
    print(git("rev-parse", "HEAD"), file_hash(policy), before, after,
          run.returncode, run.stdout.strip(), run.stderr.strip(), flush=True)
    assert run.returncode == expected and reason in run.stdout
    if expected or before != "absent":
        assert before == after


def snapshot(name, parent, changes, extra=None):
    # A private index leaves the producer's checkout and current branch alone.
    os.environ["GIT_INDEX_FILE"] = "/trial/scratch-index"
    try:
        git("read-tree", parent)
        for path, data in changes.items():
            if data is None:
                git("update-index", "--force-remove", "--", str(path))
                continue
            mode, body = data if isinstance(data, tuple) else ("100644", data)
            oid = git("hash-object", "-w", "--stdin", data=body)
            git("update-index", "--add", "--cacheinfo", mode, oid, str(path))
        tree = git("write-tree")
        opts = ["-p", parent]
        if extra:
            opts.extend(["-p", extra])
        tip = git("commit-tree", tree, *opts, "-m", name)
        git("update-ref", "refs/heads/" + name, tip)
        return tip
    finally:
        del os.environ["GIT_INDEX_FILE"]


def package(label):
    src = ROOT / label
    proof = src / "proof"
    fault = ROOT / "rounding"
    attempt = (src / "id").read_text().strip()
    v = json.loads((src / "verdict.json").read_bytes())
    policy = json.loads((ROOT / "policy").read_bytes())
    c = git("rev-parse", "HEAD")
    base = git("rev-parse", "main")
    plan = file_hash(PLAN)
    assert v["result"] == "accepted" and v["revision"] == c and v["base"] == base
    assert v["smt"]["plan_sha256"] == plan == file_hash(ROOT / "plan.json")
    assert len(v["smt"]["receipts"]) == 6
    for n in range(6):
        hashes = "".join(file_hash(proof / f"run{n}" / key) for key in FILES)
        assert digest(hashes.encode()) == v["smt"]["receipts"][n]
    refused = json.loads((fault / "verdict.json").read_bytes())
    assert refused["result"] == "refused"
    refused_id = (fault / "id").read_text().strip()
    data = {}
    for path in paths():
        if path == "refused.json":
            body = encode(dict(attempt=refused_id, verdict=refused,
                               results=[json.loads((fault / f"proof/run{n}/result.json").read_bytes())
                                        for n in range(6)]))
        elif path == "controls.log":
            body = (ROOT / "produce.log").read_bytes()
        elif "witness-" in path:
            body = (fault / "proof" / path).read_bytes()
        elif path.startswith("regression-"):
            body = (src / path).read_bytes()
        else:
            body = (proof / path).read_bytes()
            if path.endswith("/result.json"):
                # Keep the original result bytes recoverable, including whitespace.
                raw = json.loads(body)
                assert "attempt" not in raw
                body = b'{"attempt":' + encode(attempt) + b',' + body[1:]
                assert json.loads(body) == dict(raw, attempt=attempt)
        data[PROOF / path] = body
    assert sorted(map(str, data)) == policy["paths"]
    files = {str(k): dict(bytes=len(b), sha256=digest(b)) for k, b in data.items()}
    manifest = dict(base=base, revision=c, attempt=attempt, plan_sha256=plan,
                    repaired=refused_id, files=files, executables={
                        name: file_hash(path) for name, path in [
                            ("core", ROOT / "bin/core"), ("z3", ROOT / "z3/usr/bin/z3"),
                            ("lower", ROOT / "target/debug/sg6-lower"),
                            ("base", proof / "base/run"), ("edit", proof / "edit/run")]})
    assert "absent" not in manifest["executables"].values()
    data[PROOF / "manifest.json"] = encode(manifest)
    binding = digest(encode(manifest))
    v["smt"].update(attempt=attempt, manifest=binding, repaired=refused_id)
    data[VERDICT] = encode(v)
    policy.update(revision=c, base=base, plan_sha256=plan, declaration=file_hash(DECL),
                  manifest=binding, verdict=digest(data[VERDICT]), attempt=attempt,
                  hashes=v["hashes"], date=str(datetime.date.today()))
    registration = OUT / label
    save(registration, encode(policy))
    registration.chmod(0o444)
    assert not LEDGER.exists()
    for path, body in data.items():
        save(path, body)
    record(registration)
    data[LEDGER] = LEDGER.read_bytes()
    assert json.loads(data[LEDGER])["verdict_sha256"] == policy["verdict"]
    record(registration)
    return data


def main():
    os.chdir(ROOT / "src")
    OUT.mkdir()
    c = git("rev-parse", "HEAD")
    assert git("rev-parse", "--abbrev-ref", "HEAD") == "step/trial"
    assert len({(ROOT / k / "id").read_text() for k in ["rounding", "A", "B"]}) == 3
    assert all(not git("ls-tree", c, str(path)) for path in [LEDGER, PROOF, VERDICT])
    a = package("A")
    snapshot("foreign", c, a)
    LEDGER.unlink()
    b = package("B")
    snapshot("P", c, b)
    git("bundle", "create", str(OUT / "clean.bundle"), "P", "main")
    print("P", git("rev-parse", "P"), "C", c)


if __name__ == "__main__":
    main()
