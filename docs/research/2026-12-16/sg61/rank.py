"""Filter the native files and decimal changes by the frozen SG61 ranges."""
from hashlib import sha256
import json
from pathlib import Path
import re

RANGES = ((33, 73), (76, 79), (192, 212), (323, 329), (420, 454))
OUT = Path("out")
SOURCE = Path("base/src/bits.rs")


def digest(data):
    return sha256(data).hexdigest()


def pools():
    source = SOURCE.read_bytes()
    assert digest(source) == "1a93ef854a946dc614e8e0d536eefa3f4bdb34516730795d12c52e5e4bbf2435"
    lines = source.splitlines(keepends=True)
    records = json.loads((OUT / "mutations.json").read_text())["mutants"]
    native, literal = {}, {}
    for lo, hi in RANGES:
        left, right = b"".join(lines[:lo-1]), b"".join(lines[hi:])
        for m in records:
            site = m["site"]
            if lo <= site["start_line"] <= site["end_line"] <= hi:
                data = Path("native", m["file"]).read_bytes()
                assert digest(data) == m["sha256"]
                if data.startswith(left) and data.endswith(right):
                    native[m["sha256"]] = (site["start_line"], m["operator"], data)
        for i in range(lo-1, hi):
            match = re.search(rb"=> ([0-9]+),$", lines[i])
            if match:
                n = str(int(match[1]) + 1).encode()
                edit = lines[i][:match.start(1)] + n + lines[i][match.end(1):]
                data = b"".join(lines[:i] + [edit] + lines[i+1:])
                literal[digest(data)] = (i+1, "+1", data)
    return {"native": native, "literal": literal}


def allocation(banks):
    assert all(len(pool) >= 12 for pool in banks.values())
    ranked = {arm: sorted(pool) for arm, pool in banks.items()}
    for block in (1, 2):
        for arm in ("native", "literal", "mixed"):
            for slot in range(6):
                rule, rank = arm, slot
                if arm == "mixed":
                    rule, rank = ("native", "literal")[slot % 2], slot // 2
                rank += (block - 1) * 6
                sha = ranked[rule][rank]
                line, operator, data = banks[rule][sha]
                name = f"{block}-{arm}-{slot+1}"
                yield name, dict(rule=rule, rank=rank+1, line=line, operator=operator, sha256=sha), data


if __name__ == "__main__":
    banks = pools()
    print({k: len(v) for k, v in banks.items()})
    files = OUT / "edits"
    files.mkdir()
    choices = {}
    for name, record, data in allocation(banks):
        (files / name).write_bytes(data)
        choices[name] = record
    (OUT / "selection.json").write_text(json.dumps(choices, indent=2) + "\n")
