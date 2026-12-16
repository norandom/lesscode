"""Build a fixed cycle of mapping exchanges without consulting test results."""
from hashlib import sha256
import json
from pathlib import Path

OUT = Path("out")
OLD = Path("old/out")
SOURCE = Path("old/base/src/bits.rs").read_bytes()
ALPHABET = b"0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:"


def digest(data):
    return sha256(data).hexdigest()


def replace(fragment, substitute):
    assert SOURCE.count(fragment) == 1
    return SOURCE.replace(fragment, substitute)


def edits():
    assert digest(SOURCE) == "1a93ef854a946dc614e8e0d536eefa3f4bdb34516730795d12c52e5e4bbf2435"
    marker = b"fn alphanumeric_digit(character: u8) -> u16 {\n"
    yield "identity", "-", replace(marker, marker + b"    let character = character;\n")
    yield "wrong", "-", replace(b"b'-' => 41,", b"b'-' => 40,")
    line = b"            let length = chunk.len() * 5 + 1;"
    yield "pair", "-", replace(line, b'            let number = if data == b"00" { 1 } else { number };\n'+line)
    for name, info in json.loads((OLD / "selection.json").read_text()).items():
        if "-mixed-" not in name:
            data = (OLD / "edits" / name).read_bytes()
            assert digest(data) == info["sha256"]
            yield name, "-", data
    order = sorted(ALPHABET, key=lambda x: digest(b"SG62"+bytes([x])))
    for i, a in enumerate(order):
        b = order[(i+1) % len(order)]
        mapping = f"    let character = match character {{ {a} => {b}, {b} => {a}, c => c }};\n"
        yield f"swap-{i:02}", bytes([a, b]).hex(), replace(marker, marker+mapping.encode())


def manifest():
    rows = [(name, pair, digest(data)) for name, pair, data in edits()]
    assert len(rows) == len(set(r[2] for r in rows)) == 72
    return "".join(f"{n}\t{pair}\t{sha}\n" for n, pair, sha in rows)


if __name__ == "__main__":
    Path("out/choices.tsv").write_text(manifest())
