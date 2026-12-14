"""Call the Rust boundaries from the unchanged SG39 challenge driver."""
from datetime import datetime, timezone
import subprocess as sp
from bind import current, old, root, require, Refused


def invoke(repo, operation, *args):
    command = [root / "verifier/target/debug/lifecycle", operation, current,
               old / "plan.json", datetime.now(timezone.utc).date().isoformat(), *args]
    result = sp.run(command, cwd=repo, stdout=sp.PIPE, text=True, timeout=30)
    text = result.stdout.strip()
    if result.returncode == 1 and text.startswith("refused "):
        raise Refused(text.removeprefix("refused "))
    require(result.returncode == 0, "unexpected Rust exit")
    return text


def record(repo):
    return invoke(repo, "record")


def guard(repo, revision):
    return invoke(repo, "guard", revision)
