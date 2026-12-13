"""Create independent controls in the disposable producer, only after P passes."""
import json
import os
import subprocess as sp
import time
from pathlib import Path

from package import (OUT, RECORD, ROOT, file_hash, git, record, save, snapshot)
from policy import (DECL, LEDGER, PLAN, PROOF, REASON, VERDICT, digest, encode)


def barrier(tag, policy, c, original):
    directory = ROOT / tag
    directory.mkdir()
    env = dict(os.environ, SG13_BARRIER=str(directory), SG13_POLICY=str(policy))
    with sp.Popen(RECORD, stdout=sp.PIPE, text=True, env=env) as proc:
        for _ in range(500):
            if (directory / "ready").exists():
                break
            assert proc.poll() is None
            time.sleep(.02)
        assert (directory / "ready").read_text() == "validated"
        assert not LEDGER.exists()
        if tag == "R1":
            save(directory / "new", original + b" ")
            (directory / "new").replace(VERDICT)
            assert json.loads(VERDICT.read_bytes()) == json.loads(original)
            status, diagnostic = 0, "recorded"
        elif tag == "R2head":
            git("update-ref", "HEAD", git("rev-parse", "G1c"), c)
            status, diagnostic = 1, "candidate moved"
        else:
            save(LEDGER, b'{"previous":"","result":"injected"}\n')
            status, diagnostic = 1, "ledger predecessor changed"
        before = file_hash(LEDGER)
        (directory / "resume").touch()
        out, _ = proc.communicate(timeout=15)
        print(tag, "barrier reached", git("rev-parse", "HEAD"), file_hash(policy),
              digest(original), file_hash(VERDICT), before, file_hash(LEDGER),
              proc.returncode, out.strip(), flush=True)
        assert proc.returncode == status and diagnostic in out
        if status:
            assert before == file_hash(LEDGER)
        else:
            assert json.loads(LEDGER.read_bytes())["verdict_sha256"] == digest(original)
        if tag == "R2head":
            git("update-ref", "HEAD", c, git("rev-parse", "G1c"))
        LEDGER.unlink(missing_ok=True)
        save(VERDICT, original)


def main():
    os.chdir(ROOT / "src")
    c = git("rev-parse", "HEAD")
    fixture = OUT / "B"
    p = json.loads(fixture.read_bytes())
    assert p["revision"] == c
    e = git("rev-parse", "P")
    verdict = VERDICT.read_bytes()
    ledger = LEDGER.read_bytes()
    query = PROOF / "run2/compare-base-edit.smt2"
    receipt = PROOF / "run2/result.json"
    build = Path("model/Cargo.toml")
    altered = {build: build.read_bytes() + b"\n"}
    empty = snapshot("G1c", c, {})
    git("update-ref", "HEAD", empty, c)
    record(fixture, expected=1, reason="candidate moved")
    git("update-ref", "HEAD", c, empty)
    snapshot("G1e", e, {})
    other = snapshot("other", c + "^", {Path("model/src/measure.rs"):
                                       Path("model/src/measure.rs").read_bytes()})
    assert other != c and git("rev-parse", other + "^{tree}") == git("rev-parse", c + "^{tree}")

    def change(name, delta, parent=c, extra=None):
        # Construct E's full output set independently of any on-disk mutation.
        data = {Path(path): Path(path).read_bytes() for path in p["paths"]}
        data.update({VERDICT: verdict, LEDGER: ledger,
                     PROOF / "manifest.json": (PROOF / "manifest.json").read_bytes()})
        snapshot(name, parent, {**data, **delta}, extra)

    change("G2", altered)
    change("G3", {DECL: None})
    foreign = sp.check_output(["git", "show", f"foreign:{receipt}"])
    change("G4", {receipt: foreign})
    change("G5", {query: None})
    change("G6", {VERDICT: None})
    del p["plan_sha256"]
    save(OUT / "noplan", encode(p))
    change("G9merge", {}, extra=git("rev-parse", "main"))
    change("G9other", {}, parent=other)
    change("G10dup", {LEDGER: ledger * 2})
    change("G10link", {query: ("120000", b"result.json")})
    change("R1", {VERDICT: verdict + b" "})
    without = json.loads(verdict)
    del without["smt"]
    controls = [
        ("missing", receipt, None, "missing"),
        ("refused", receipt, (ROOT / "rounding/proof/run2/result.json").read_bytes(), "artifact mismatch"),
        ("removed", VERDICT, encode(without), "unregistered verdict"),
        ("disabled", PLAN, PLAN.read_bytes().replace(b'"required": true', b'"required": false'), "untrusted plan"),
        ("receipt", receipt, receipt.read_bytes() + b" ", "artifact mismatch"),
        ("verdict", VERDICT, verdict + b" ", "unregistered verdict"),
    ]
    for name, path, body, why in controls:
        prior = path.read_bytes()
        assert prior != body
        change(name, {path: body})
        if path == PLAN:
            disabled = dict(p, plan_sha256=digest(body))
            save(OUT / "disabled-plan", encode(disabled))
            record(OUT / "disabled-plan", expected=1, reason=why)
        else:
            if body is None:
                path.unlink()
            else:
                save(path, body)
            record(fixture, expected=1, reason=why)
            save(path, prior)
    assert LEDGER.read_bytes() == ledger
    LEDGER.unlink()
    for tag in ["R1", "R2head", "R2ledger"]:
        barrier(tag, fixture, c, verdict)
    VERDICT.unlink()
    record(fixture, "--override", "--reason", "  ", expected=1, reason="reason")
    record(fixture, "--override", "--reason", REASON)
    override = {LEDGER: LEDGER.read_bytes()}
    snapshot("O", c, override)
    snapshot("Ochanged", c, {**override, **altered})
    git("bundle", "create", str(OUT / "controls.bundle"), "--branches")


if __name__ == "__main__":
    main()
