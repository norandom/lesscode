"""A paused older invoker may finish but must never become selected again."""
import json
import signal
import subprocess as sp
import time
from bind import current, encode, git, ledger, out, require, root
from challenge import cases, judge, trial_copy
from lifecycle import guard, record

binary = root / "verifier/target/debug/invoke"
results = root / "results/sg42"


def paused(name, stage):
    folder = results / name
    process = sp.Popen([binary, folder, stage], stdin=sp.PIPE, stderr=sp.PIPE)
    deadline = time.monotonic() + 1050
    while not (folder / "paused").exists():
        if process.poll() is not None:
            raise RuntimeError(process.stderr.read().decode())
        if time.monotonic() > deadline:
            process.kill()
            raise TimeoutError(name)
        time.sleep(0.1)
    require((folder / "paused").read_text() == stage, "pause")
    require(current.read_bytes() == (folder / "start.json").read_bytes(), "begin")
    return process


def refuse_pending():
    repo = trial_copy("pending", cases["control"])
    revision = json.loads((out / "control.json").read_bytes())["commit"]
    git(repo, "fetch", "-q", root / "history", revision)
    observed = [judge(record, repo), judge(guard, repo, revision)]
    require(not (repo / ledger).exists(), "pending append")
    require(observed == ["refused incomplete check"] * 2, "pending accepted")
    return observed


def interleave():
    older = paused("older", "validated")
    newer = paused("newer", "begin")
    start = current.read_bytes()
    newer.terminate()
    require(newer.wait(timeout=10) == -signal.SIGTERM, "interruption")
    require(current.read_bytes() == start, "interrupted selection")
    _, error = older.communicate(b"resume\n", timeout=30)
    require(older.returncode == 1 and error.endswith(b"unpublished: superseded\n"), error)
    require(current.read_bytes() == start, "stale publication")
    require(not (results / "older/end.json").exists(), "stale success")
    (results / "pending.json").write_bytes(start)
    return dict(older=error.decode().splitlines()[-1], newer=newer.returncode, pair=refuse_pending())


def invalid():
    dest = results / "invalid"
    result = sp.run([binary, dest], stderr=sp.PIPE, timeout=180)
    (results / "invalid.log").write_bytes(result.stderr)
    require(result.returncode == 1 and b"Refused: solver" in result.stderr, "wrong validation failure")
    require(current.read_bytes() == (dest / "start.json").read_bytes(), "failed publication")
    require(not (dest / "bundle").exists(), "invalid seal")


def retry():
    dest = out / "retry"
    solver = root / "solver/usr/bin/z3"
    withheld = solver.with_suffix(".withheld")
    solver.rename(withheld)
    try:
        result = sp.run([binary, dest], timeout=950)
    finally:
        withheld.rename(solver)
    require(result.returncode == 1 and (dest / "status").read_text() == "1", "retry")
    require(current.read_bytes() == (dest / "start.json").read_bytes(), "failed retry")
    (dest / "end.json").write_bytes(current.read_bytes())


report = interleave()
invalid()
retry()
folders = [out / name for name in ("first", "selected", "retry")]
folders += [results / name for name in ("older", "newer", "invalid")]
ids = [json.loads((p / "start.json").read_bytes())["attempt"] for p in folders]
require(len(set(ids)) == 6, "repeated identity")
(results / "outcomes.json").write_bytes(encode(dict(report, attempts=ids)))
print(report)
