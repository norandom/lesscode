"""Verify the stored verdict and public record against an uninstrumented replay."""
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import sys

out = Path("results")
controls = {"4000000": (False, False, False), "1111111": (True, False, False),
            "1240000": (True, True, False), "1000000": (True, True, True)}
path = out / "training-controls.json"

def observe_controls():
    records = {}
    with socket.socket(socket.AF_UNIX) as client:
        client.connect("/trial/adapter.sock")
        transport = client.makefile("rwb")
        def observe(query):
            transport.write((query + "\n").encode())
            transport.flush()
            return json.loads(transport.readline())
        for word, expected in controls.items():
            clean = observe(word)
            observation = observe("T" + word)
            changed = json.loads(observation["record"])
            checks = observation["checks"]
            measured = (bool(checks), any(c["computed"] != c["stored"] for c in checks), clean != changed)
            records[word] = dict(clean=clean, training=changed, checks=checks,
                                 expected=expected, observed=measured)
        transport.write(b"end\n")
        transport.flush()
    path.write_text(json.dumps(records, indent=2))

def fixture(mode):
    subprocess.run([sys.executable, "adapter.py", mode], check=True)

def record_hash(record):
    raw = json.dumps(record, ensure_ascii=False, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()

def verify():
    offline = json.loads((out / "offline.json").read_bytes())
    original = (out / "streams.jsonl").read_bytes()
    assert hashlib.sha256(original).hexdigest() == (out / "stream.sha256").read_text().strip()
    fixture("observed")
    subprocess.run(["bash", "with-adapter.sh", "results/training-control-probe.log",
                    sys.executable, __file__, "observe"], check=True)
    fixture("mutant")
    with (out / "training-offline.log").open("w") as log:
        subprocess.run(["cargo", "nextest", "run", "--locked", "--manifest-path",
                        "src/tools/guide-optimizer/Cargo.toml", "--run-ignored", "only",
                        "-E", "test(=adapter::trials::histories_through_the_adapter)"],
                       env={**os.environ, "HISTORY_IN": "/trial/cases.json",
                            "HISTORY_OUT": "/trial/training-reports.json"}, check=True,
                       stdout=log, stderr=subprocess.STDOUT)
    records = json.loads(Path("training-reports.json").read_bytes())["reports"]
    training = {row["id"]: record_hash(row["value"]) for row in records}
    assert training.keys() == offline["clean"].keys()
    (out / "training.json").write_text(json.dumps(training, sort_keys=True))
    for row in map(json.loads, original.splitlines()):
        if row["training"]:
            assert row["training"]["record"] == training[row["word"]]
    for word, data in json.loads(path.read_bytes()).items():
        assert record_hash(data["training"]) == training[word]
        assert record_hash(data["clean"]) == offline["clean"][word]
        assert data["observed"] == data["expected"], (word, data["observed"])

if __name__ == "__main__":
    if sys.argv[1:] == ["observe"]:
        observe_controls()
    else:
        try:
            verify()
        finally:
            fixture("clean")
