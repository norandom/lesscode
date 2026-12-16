"""Run every frozen source file through the same five integration and crate suites."""
from datetime import datetime, timezone
from pathlib import Path
import shutil

from cases import OUT, SOURCE, changes, digest, manifest
from run import NEXT, TARGET, TESTS, command  # SG62 helper uses the current trial and out directories

PRIOR = Path("sg62")
OLD = PRIOR / "old"


def execute(name, data):
    print(name, digest(data), datetime.now(timezone.utc).isoformat(), flush=True)
    TARGET.write_bytes(data)
    assert TARGET.read_bytes() == data
    code, raw = command(name, NEXT)
    assert code in (0, 100) and b"117 tests run:" in raw and b"0 skipped" in raw
    docs, result = command(name+"-doc", "cargo test --locked --offline --doc")
    assert b"test result:" in result and b"2 ignored;" in result
    assert command(name+"-build", "cargo build --locked --offline --lib")[0] == 0
    assert command(name+"-rustc", "rustc --edition=2021 ../sg62/old/observe.rs -L dependency=target/debug/deps "
                   "--extern qrcode=target/debug/libqrcode.rlib -o ../observer")[0] == 0
    rc, values = command(name+"-values", "../observer", (OLD / "out/inputs.tsv").read_bytes())
    assert rc == 0 and len(values.splitlines()) == 2432
    earlier = PRIOR / "out" / (name+"-values.log")
    if earlier.exists():
        assert values == earlier.read_bytes()
    if name in ("before", "after", "identity"):
        assert code == docs == 0 and values == (OLD / "out/setup-values.log").read_bytes()
    if name in ("pair", "single", "wrong"):
        assert code == 100


if __name__ == "__main__":
    assert TARGET.read_bytes() == SOURCE and (OUT / "choices.tsv").read_text() == manifest()
    TESTS.mkdir()
    for path in (OLD / "out/regression.rs", PRIOR / "compact.rs", PRIOR / "alphabet.rs", Path("segments.rs")):
        shutil.copyfile(path, TESTS / path.name)
    execute("before", SOURCE)
    for name, pair, data in changes():
        execute(name, data)
    execute("after", SOURCE)
