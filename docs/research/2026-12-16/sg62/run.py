"""Run the frozen changes one at a time in a fresh copy of the archived crate."""
from datetime import datetime, timezone
from pathlib import Path
import shutil
import subprocess

from freeze import OLD, OUT, SOURCE, digest, edits, manifest

TARGET = Path("trial/src/bits.rs")
TESTS = Path("trial/tests")
NEXT = "cargo nextest run --locked --offline --color never --no-fail-fast"


def command(name, args, stdin=None):
    run = subprocess.run(args.split(), cwd="trial", timeout=120, input=stdin,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (OUT / (name+".log")).write_bytes(run.stdout)
    assert b"could not compile" not in run.stdout, name
    return run.returncode, run.stdout


def execute(name, data):
    print(name, digest(data), datetime.now(timezone.utc).isoformat(), flush=True)
    TARGET.write_bytes(data)
    assert TARGET.read_bytes() == data
    code, raw = command(name, NEXT)
    assert code in (0, 100) and b"115 tests run:" in raw and b"0 skipped" in raw
    docs, result = command(name+"-doc", "cargo test --locked --offline --doc")
    assert b"test result:" in result and b"2 ignored;" in result
    assert command(name+"-build", "cargo build --locked --offline --lib")[0] == 0
    assert command(name+"-rustc", "rustc --edition=2021 ../old/observe.rs -L dependency=target/debug/deps "
                   "--extern qrcode=target/debug/libqrcode.rlib -o ../observer")[0] == 0
    rc, values = command(name+"-values", "../observer", (OLD / "inputs.tsv").read_bytes())
    assert rc == 0 and len(values.splitlines()) == 2432
    if name in ("before", "after", "identity"):
        assert code == docs == 0 and values == (OLD / "setup-values.log").read_bytes()
    if name == "wrong":
        assert code == 100 and values == (OLD / "wrong-values.log").read_bytes()
    if name == "pair":
        assert values.splitlines()[45] != (OLD / "setup-values.log").read_bytes().splitlines()[45]


if __name__ == "__main__":
    assert TARGET.read_bytes() == SOURCE and (OUT / "choices.tsv").read_text() == manifest()
    TESTS.mkdir()
    for path in (OLD / "regression.rs", Path("compact.rs"), Path("alphabet.rs")):
        shutil.copyfile(path, TESTS / path.name)
    execute("before", SOURCE)
    for name, pair, data in edits():
        execute(name, data)
    execute("after", SOURCE)
