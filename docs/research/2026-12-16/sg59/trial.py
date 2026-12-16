"""Run once in a new disposable /trial after ordinary planning."""
from pathlib import Path
import json
import shutil
import subprocess as sp
import time

from cases import changes, digest, observer, population, regression

if not __debug__:
    raise RuntimeError("Enable assertions")
out = Path("out")
root = Path("experiment")
src = root / "src/key.rs"
flags = "--locked --offline --all-features"
start = time.monotonic()


def command(label, args, expected=0, markers=()):
    result = sp.run(args.split(), cwd=root, stdout=sp.PIPE, stderr=sp.STDOUT, timeout=120)
    log = result.stdout.decode()
    (out / (label + ".log")).write_text(log)
    assert result.returncode == expected and all(m in log for m in markers), (label, log[-800:])
    return log


def suite(label, data, protected=False):
    src.write_bytes(data)
    # Force Cargo to notice every replacement, even if its length is unchanged.
    src.touch()
    (root / "src/lib.rs").touch()
    cmd = f"cargo nextest run {flags} --color never --no-fail-fast"
    if label == "invalid":
        command(label, cmd, 101, ("literal out of range for", "4294967296"))
        return
    if protected and label.isdigit():
        command("pin-" + label, cmd, 100,
                ("3 tests run: 2 passed, 1 failed, 0 skipped", "panicked at tests/legacy.rs"))
        return
    prefix = ("pin-" if protected else "") + label
    count = 3 if protected else 2
    command(prefix, cmd, markers=(f"{count} tests run: {count} passed, 0 skipped",))
    command(prefix + "-doc", f"cargo test {flags} --doc", markers=("4 passed; 0 failed",))


def observe(label):
    command(label + "-build", f"cargo build {flags} --lib")
    command(label + "-compile", "rustc --edition=2021 ../out/observe.rs -L dependency=target/debug/deps "
            "--extern keyboard_types=target/debug/libkeyboard_types.rlib -o ../probe")
    values = command(label + "-values", "../probe").splitlines()
    assert len(values) == len(keys) and all(v.isdecimal() for v in values)
    return list(map(int, values))


shutil.copytree("keys", root)
original = src.read_bytes()
keys = population()
(out / "observe.rs").write_text(observer(keys))
variants = dict(changes(original))
manifest = {name: digest(data) for name, data in variants.items()}
(out / "variants.json").write_text(json.dumps(manifest, indent=2))
assert len(set(manifest.values())) == 33
for label in ("baseline", "repeat", "equivalent", "invalid"):
    suite(label, variants.get(label, original))
    if label == "baseline":
        expected = observe(label)
    elif label != "invalid":
        assert observe(label) == expected
    print(label, "control passed", flush=True)

helper = root / "src/lib.rs"
clean = helper.read_bytes()
fault = clean.replace(b'expect("empty string")', b'expect("")')
mutant, = json.loads((out / "run.json").read_text())["mutants"]
assert mutant["sha256"] == digest(fault) and mutant["class"] == "survived"
helper.write_bytes(fault)
suite("native", original)
assert observe("native") == expected
helper.write_bytes(clean)

witnesses = {}
for label, data in variants.items():
    if not label.isdigit():
        continue
    suite(label, data)
    actual = observe(label)
    changed = [i for i in range(len(keys)) if actual[i] != expected[i]]
    if changed:
        i = changed[0]
        witnesses[label] = (keys[i], expected[i])
    print(label, len(changed), "differences", flush=True)

test = regression(witnesses.values())
(out / "legacy.rs").write_text(test)
(root / "tests").mkdir()
(root / "tests/legacy.rs").write_text(test)
with (root / "Cargo.toml").open("a") as cargo:
    cargo.write('\n[[test]]\nname = "legacy"\npath = "tests/legacy.rs"\n')
suite("clean", original, True)
for label in witnesses:
    suite(label, variants[label], True)
    print(label, "detected", flush=True)
suite("closing", original, True)
print("Closed in", round(time.monotonic() - start, 2), "seconds")
