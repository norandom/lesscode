"""Add the frozen third reader to R342's matrix in disposable scratch."""

from pathlib import Path
import os

source = Path(os.environ["K"]) / "matrix.py"
target = Path(os.environ["W"]) / "kit/matrix.py"
text = source.read_text()
changes = {
    "for reader in ['old','new']:": "for reader in ['old','new','third']:",
    "assert len(records)<=630": "assert len(records)<=945",
    "assert len(records)==624": "assert len(records)==936",
    "assert sum(r[5]==0 for r in records)==120": "assert sum(r[5]==0 for r in records)==180",
}
assert text.count("for reader in ['old','new']:") == 2
for before, after in changes.items():
    assert before in text, before
    text = text.replace(before, after)
target.write_text(text)
print("staged third-reader matrix")
