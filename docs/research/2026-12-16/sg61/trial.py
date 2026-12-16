"""Run from the disposable directory with a fresh trial copy of base."""
from pathlib import Path
import json
import re
import subprocess

from rank import OUT, SOURCE, digest

TARGET = Path("trial/src/bits.rs")
SUITE = Path("trial/tests/regression.rs")
CLEAN = SOURCE.read_bytes()
CASES = [line.split("\t") for line in (OUT / "inputs.tsv").read_text().splitlines()]
BASELINE = (OUT / "setup-values.log").read_text().splitlines()
NEXTEST = "cargo nextest run --locked --offline --color never --no-fail-fast"


def command(name, args, stdin=None):
    result = subprocess.run(args.split(), cwd="trial", input=stdin, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, timeout=120)
    (OUT / (name + ".log")).write_bytes(result.stdout)
    return result.returncode, result.stdout.decode()


def suite(name, data, count):
    print(name, digest(data), flush=True)
    TARGET.write_bytes(data)
    assert TARGET.read_bytes() == data
    code, log = command(name, NEXTEST)
    if "could not compile" in log:
        assert code != 0
        return "invalid"
    assert code in (0, 100) and f"{count} tests run:" in log and "0 skipped" in log
    return "failed" if code else "passed"


def observe(name, data):
    status = suite(name, data, 106)
    if status == "invalid":
        return status, []
    code, doc = command(name+"-doc", "cargo test --locked --offline --doc")
    totals = re.search(r"test result: \w+\. (\d+) passed; (\d+) failed; 2 ignored;", doc)
    assert totals and sum(map(int, totals.groups())) == 19
    assert (code == 0) == (int(totals[2]) == 0)
    if code:
        status = "failed"
    assert command(name+"-build", "cargo build --locked --offline --lib")[0] == 0
    assert command(name+"-rustc", "rustc --edition=2021 ../observe.rs -L dependency=target/debug/deps "
                   "--extern qrcode=target/debug/libqrcode.rlib -o ../observer")[0] == 0
    code, raw = command(name+"-values", "../observer", (OUT / "inputs.tsv").read_bytes())
    rows = raw.splitlines()
    assert code == 0 and len(rows) == len(CASES)
    return status, rows


def regression(indices):
    code = Path("observe.rs").read_text().split("fn main()")[0].replace("use std::io::{self, BufRead};\n", "")
    for i in sorted(indices):
        v, prior, data, kind, expected = CASES[i]
        assert kind != "diagnostic" and expected == BASELINE[i]
        payload = 'b"' + bytes.fromhex(data).decode() + '"'
        code += (f"#[test]\nfn case_{i}() {{\n"
                 f'    assert_eq!(append({v}, {str(prior=="1").lower()}, {payload}), "{expected}");\n}}\n\n')
    return code


def main():
    assert not SUITE.exists() and TARGET.read_bytes() == CLEAN
    assert len(BASELINE) == len(CASES) == 2432
    assert all(r[4] == x for r, x in zip(CASES, BASELINE) if r[3] != "diagnostic")
    hyphen = b"b'-' => 41,"
    assert CLEAN.count(hyphen) == 1
    assert observe("repeat", CLEAN) == ("passed", BASELINE)
    assert observe("equivalent", CLEAN.replace(hyphen, b"b'-' => 41_u16,")) == ("passed", BASELINE)
    status, rows = observe("wrong", CLEAN.replace(hyphen, b"b'-' => 40,"))
    assert status == "failed" and any(r[:3] == ["1", "0", b"AC-42".hex()] and x != r[4]
                                      for r, x in zip(CASES, rows))
    choices = json.loads((OUT / "selection.json").read_text())
    indices = set()
    for name, info in choices.items():
        data = (OUT / "edits" / name).read_bytes()
        assert digest(data) == info["sha256"]
        status, rows = observe(name, data)
        if status == "passed":
            for i, x in enumerate(rows):
                if CASES[i][3] != "diagnostic" and x != BASELINE[i]:
                    indices.add(i)
                    break
    code = regression(indices)
    (OUT / "regression.rs").write_text(code)
    SUITE.parent.mkdir()
    SUITE.write_text(code)
    count = 106 + len(indices)
    assert suite("before", CLEAN, count) == "passed"
    for name in choices:
        suite(name+"-protected", (OUT / "edits" / name).read_bytes(), count)
    assert suite("after", CLEAN, count) == "passed"


if __name__ == "__main__":
    main()
