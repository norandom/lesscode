"""Serial comparison in a new /trial with the SG60 selection frozen."""
import json
from pathlib import Path
import subprocess as sp

from select_cases import OUT, SOURCE, digest

if not __debug__:
    raise RuntimeError("Enable assertions")
original = SOURCE.read_bytes()
src = Path("trial/src/date.rs")
panel = json.loads((OUT / "inputs.json").read_text())
selected = json.loads((OUT / "selected.json").read_text())
inputs = list(panel)
expected = list(panel.values())


def command(label, args, stdin="", allowed=(0,)):
    result = sp.run(args.split(), cwd="trial", input=stdin, text=True, timeout=120,
                    stdout=sp.PIPE, stderr=sp.STDOUT)
    (OUT / (label + ".log")).write_text(result.stdout)
    assert result.returncode in allowed, (label, result.returncode, result.stdout[-800:])
    return result.returncode, result.stdout


def install(data):
    src.write_bytes(data)
    assert digest(src.read_bytes()) == digest(data)


def suite(name, count=7):
    status, log = command(name, "cargo nextest run --locked --offline --color never --no-fail-fast",
                          allowed=(0, 100, 101))
    if status == 101:
        assert "could not compile" in log
        return "invalid"
    assert f"{count} tests run:" in log and "0 skipped" in log
    return "detected" if status else "survived"


def observe(name):
    _, docs = command(name + "-doc", "cargo test --locked --offline --doc")
    assert "0 passed; 0 failed" in docs
    command(name + "-build", "cargo build --locked --offline --lib")
    command(name + "-compile", "rustc --edition=2021 ../observe.rs -L dependency=target/debug/deps "
            "--extern httpdate=target/debug/libhttpdate.rlib -o ../observer")
    _, log = command(name + "-values", "../observer", "\n".join(inputs) + "\n")
    actual = log.splitlines()
    assert len(actual) == len(inputs)
    assert all(v in ("panic", "err") or v.isdecimal() for v in actual)
    return [i for i, v in enumerate(actual) if expected[i] != v]


def regression(indices):
    test = ['use std::time::UNIX_EPOCH;', '',
            'fn seconds(text: &str) -> Option<u64> {',
            '    httpdate::parse_http_date(text).ok().map(|t| t.duration_since(UNIX_EPOCH).unwrap().as_secs())',
            '}']
    for i in indices:
        result = "None" if expected[i] == "err" else f"Some({expected[i]})"
        test.extend(["", "#[test]", f"fn case_{i}() {{",
                     f'    assert_eq!(seconds("{inputs[i]}"), {result});', "}"])
    return "\n".join(test) + "\n"


def variant(name):
    data = (OUT / "edits" / name).read_bytes()
    assert digest(data) == selected[name]["sha256"]
    return data


jan = b'b" Jan " => 1,'
assert original.count(jan) == 1
for label, data in [("clean", original), ("repeat", original),
                    ("equivalent", original.replace(jan, b'b" Jan " => 1_u8,')),
                    ("wrong", original.replace(jan, b'b" Jan " => 2,'))]:
    install(data)
    status = suite(label)
    changed = observe(label)
    if label == "wrong":
        assert status == "detected" and 0 in changed
    else:
        assert status == "survived" and not changed, changed[:5]
    print(label, status, len(changed), flush=True)

witnesses = set()
for name in selected:
    install(variant(name))
    status = suite(name)
    changed = [] if status == "invalid" else observe(name)
    if status == "survived" and changed:
        witnesses.add(changed[0])
    print(name, status, len(changed), flush=True)

pin = Path("trial/tests/regression.rs")
pin.parent.mkdir()
pin.write_text(regression(sorted(witnesses)))
(OUT / "regression.rs").write_text(pin.read_text())
for name in ["clean", *selected, "closing"]:
    install(original if name in ("clean", "closing") else variant(name))
    status = suite("pin-" + name, 7 + len(witnesses))
    if name in ("clean", "closing"):
        assert status == "survived"
    print("pin", name, status, flush=True)
