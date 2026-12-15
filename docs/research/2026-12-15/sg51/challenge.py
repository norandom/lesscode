"""Live capture faults, then interrupt the ordinary checker on the same revision."""
import os
import signal
import subprocess
import time
from datetime import datetime, timezone

from capture import archive, clean, contract, current, digest, git, out, read, root, write
from exercise import expected, invoke, matrix, prepare, restore, row, success

live = root / "live"


def refuse(case, reason):
    restore()
    row.unlink()
    invoke("record", case, "refused " + reason)
    row.write_bytes(expected)
    invoke("record", case + "-existing", "refused " + reason)
    invoke("guard", case, "refused " + reason, clean)


def change(case, name, replacement=None):
    target = live / name
    saved = target.read_bytes()
    try:
        if replacement is None:
            target.unlink()
            refuse(case, "missing capture")
        else:
            data = (live / replacement).read_bytes()
            assert data != saved
            target.write_bytes(data)
            refuse(case, "changed capture")
    finally:
        target.write_bytes(saved)


def interrupt():
    prior = read(current)
    folder = archive / "retry"
    folder.mkdir()
    link = read(archive / "repair/attempt.json")
    write(folder / "attempt.json", dict(link, previous=prior["revision"]))
    work = root / "check-retry"
    with (folder / "check.log").open("wb") as stream:
        process = subprocess.Popen(["/trial/bind", "check", work], start_new_session=True,
                                   stdout=stream, stderr=subprocess.STDOUT)
        try:
            limit = time.monotonic() + 25
            while not (work / "base").is_dir():
                assert process.poll() is None and time.monotonic() < limit
                time.sleep(0.01)
            pending = read(current)
            print("native retry started", pending["id"], pending["revision"], pending["plan"])
        finally:
            os.killpg(process.pid, signal.SIGTERM)
            assert process.wait(timeout=5) == -signal.SIGTERM
    assert pending == read(current) == read(live / "4/start.json")
    assert pending["id"] == prior["id"] + 1 and "files" not in pending
    assert all(prior[k] == pending[k] for k in ("revision", "base", "plan", "declaration"))
    assert not (live / "4/end.json").exists()
    refuse("interrupted", "incomplete check")


def run():
    assert __debug__
    print(datetime.now(timezone.utc), "begin")
    pins = prepare()
    os.environ.update(CONTRACT=str(contract), CONTRACT_SHA=digest(contract))
    git("switch", "-q", "--detach", pins["revision"])
    success()
    matrix(pins)
    for index, key in enumerate(("1/1", "1/2", "3/1")):
        for ext in (".smt2", ".out"):
            change("missing-" + key + ext, key + ext)
            other = ["1/2", "1/1", "1/2"][index]
            change("swap-" + key + ext, key + ext, other + ext)
    change("stale-link", "3/attempt.json", "2/attempt.json")
    change("stale-replay", "1/receipt.json", "3/receipt.json")
    restore()
    invoke("guard", "restored", "accepted", clean)
    git("bundle", "create", str(out / "cases.bundle"), "--branches")
    interrupt()
    print(datetime.now(timezone.utc), "complete")


if __name__ == "__main__":
    run()
