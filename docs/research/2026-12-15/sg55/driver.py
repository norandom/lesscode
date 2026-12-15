"""Run the frozen probes externally while the serial checker is paused."""
import os
from pathlib import Path
import subprocess as sp
import time

assert __debug__
trial = Path("/trial")
gates = trial / "gates"
gates.mkdir()


def exercise(path):
    attempt, stage = path.stem.split("-")
    worker = Path(path.read_text())
    path.rename(path.with_suffix(".seen"))
    script, argument = {
        "build": ("substitute", attempt),
        "input": ("inject", str(trial / "proofs" / attempt)),
        "pending": ("before", attempt),
    }[stage]
    log = trial / "out" / f"{path.stem}.log"
    with log.open("ab") as output:
        result = sp.run(["python3", "-Bu", trial / (script + ".py"), argument],
                        env=dict(os.environ, SG51=attempt), cwd=worker,
                        stdout=output, stderr=sp.STDOUT, timeout=290)
    path.with_suffix(".done" if result.returncode == 0 else ".failed").touch()
    return result.returncode


failed = False
with sp.Popen(["python3", "-Bu", "replay.py"]) as replay:
    while replay.poll() is None:
        for ready in gates.glob("*.ready"):
            failed |= exercise(ready) != 0
        time.sleep(0.02)
    assert replay.returncode == 0 and not failed
expected = {f"{i}-{stage}" for i in [1, 3] for stage in ["build", "input", "pending"]}
assert {p.stem for p in gates.glob("*.done")} == expected | {"2-pending"}
for case, attempt in [("missed", 1), ("pinned", 2), ("repair", 3)]:
    log = trial / "out" / f"{attempt}-pending.log"
    with (trial / "results" / case / "check.log").open("ab") as output:
        output.write(log.read_bytes())
gates.rename(trial / "out/gates")
