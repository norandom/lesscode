"""Replay prior edits and fix position-specific substitutions before testing."""
from contextlib import chdir
from pathlib import Path
import sys

sys.path.insert(0, str(Path("sg62").resolve()))
with chdir("sg62"):
    from freeze import ALPHABET, SOURCE, digest, edits, replace

OUT = Path("out")


def changes():
    with chdir("sg62"):
        prior = list(edits())
    for name, _, data in prior:
        yield name, "-", data
    marker = b"        self.push_header(Mode::Alphanumeric, data.len())?;"
    for name, old, new in [("single", "0", "1"), ("long", "12AB", "12AC")]:
        shift = f' let data = if data == b"{old}" {{ &b"{new}"[..] }} else {{ data }};'
        yield name, "-", replace(marker, marker + shift.encode())
    order = sorted(ALPHABET, key=lambda x: digest(b"SG63"+bytes([x])))
    original = b"chunk.iter().map(|b| alphanumeric_digit(*b))"
    for index, (old, new) in enumerate(zip(order[:12], order[12:24])):
        for pos, side in enumerate(["first", "second"]):
            condition = f"chunk.len() == 2 && i == {pos} && *b == {old}"
            change = f"if {condition} {{ {new} }} else {{ *b }}"
            edit = f"chunk.iter().enumerate().map(|(i, b)| alphanumeric_digit({change}))"
            yield f"{side}-{index:02}", bytes([old, new]).hex(), replace(original, edit.encode())


def manifest():
    rows = [(name, pair, digest(data)) for name, pair, data in changes()]
    assert len(rows) == len(set(r[2] for r in rows)) == 98
    return "".join(f"{n}\t{pair}\t{sha}\n" for n, pair, sha in rows)


if __name__ == "__main__":
    (OUT / "choices.tsv").write_text(manifest())
