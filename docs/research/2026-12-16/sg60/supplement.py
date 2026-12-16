"""Exploratory follow-up after freezing the primary results. Never alters out/."""
from pathlib import Path
import json
import subprocess as sp

from select_cases import OUT, SOURCE, digest

if not __debug__:
    raise RuntimeError("Enable assertions")
extra = Path("supplement")
extra.mkdir()
inputs = list(json.loads((OUT / "inputs.json").read_text()))
tests = []
# Replace each digit of the day and year, one at a time, for January 1.
for index, fields in [(0, (range(5, 7), range(12, 16))),
                      (13, (range(10, 12), range(17, 19))),
                      (26, (range(9, 10), range(20, 24)))]:
    s = inputs[index]
    for field in fields:
        for i in field:
            assert s[i].isdigit()
            value = s[:i] + 'x' + s[i+1:]
            assert value not in inputs
            tests.append(f'#[test]\nfn digit_{index}_{i}() {{\n'
                         f'    assert!(httpdate::parse_http_date("{value}").is_err());\n}}\n')
assert len(tests) == 15
test = "\n".join(tests)
(extra / "digits.rs").write_text(test)
Path("trial/tests/digits.rs").write_text(test)
selected = json.loads((OUT / "selected.json").read_text())
for name in ["clean", *selected, "closing"]:
    data = SOURCE.read_bytes()
    if name in selected:
        data = (OUT / "edits" / name).read_bytes()
        assert digest(data) == selected[name]["sha256"]
    Path("trial/src/date.rs").write_bytes(data)
    run = sp.run("cargo nextest run --locked --offline --color never --no-fail-fast".split(),
                 cwd="trial", stdout=sp.PIPE, stderr=sp.STDOUT, timeout=120)
    (extra / (name + ".log")).write_bytes(run.stdout)
    assert run.returncode in (0, 100) and b"40 tests run:" in run.stdout and b"0 skipped" in run.stdout
    if name not in selected:
        assert run.returncode == 0
