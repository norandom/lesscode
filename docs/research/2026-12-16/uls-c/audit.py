"""Offline cross-checks of the archived transcripts against earlier observations."""
import json
from pathlib import Path
import sys


def log_for(folder):
    events = [json.loads(line) for line in (folder / "log").read_text().splitlines()]
    assert len({row[0] for row in events}) == len(events)
    assert all(start < end and Path(cwd).is_absolute() and args
               for _, start, end, _, cwd, args in events)
    return {row[0]: row[3] for row in events}


def direct(lang, folder, codes):
    changed, error, state, failure, count = {
        "py": ([3, 6], "BadSignature", "cursor 0", "assert 0 == 3", "41 passed"),
        "ts": ([4, 7], "RangeError", "after 0 0", "actual: [ 0, 0 ]", "pass 10"),
        "js": ([4, 7], "TypeError", "after 0 0", "actual: [ 0, 0 ]", "pass 5"),
        "java": ([4], "java.io.IOException", "after position 4", "expected: <5> but was: <4>",
                 "33 tests successful"),
        "rs": ([6], "Err(DataTooLong)", "after 0 []", "overflow_keeps_indicator", "49 passed"),
    }[lang]
    ref = Path("results", lang + "-base-arms-sample", "out").read_bytes()
    for arm in ["base", "equivalent", "fault", "protected", "caught", "repair"]:
        if lang in ("ts", "java"):
            assert codes[arm + "-build"] == 0
        assert codes[arm + "-tests"] == (0 if arm != "caught" else 100 if lang == "rs" else 1)
        log = (folder / (arm + "-tests." + ("err" if lang == "rs" else "out"))).read_text()
        if arm == "caught":
            assert failure in log
        if arm in {"base", "equivalent", "fault"}:
            assert count in log
        if arm not in {"caught", "protected"}:
            assert codes[arm + "-oracle"] == 0
            actual = (folder / (arm + "-oracle.out")).read_bytes()
            if arm != "fault":
                assert actual == ref
                continue
            lines = actual.decode().splitlines()
            before = ref.decode().splitlines()
            assert [i for i, (a, b) in enumerate(zip(lines, before, strict=True), 1) if a != b] == changed
            assert lines[changed[-1] - 2].startswith(error)
            assert lines[changed[-1] - 1].startswith(state)
    print(lang, count, "changed lines", changed, "caught and restored")


for name in ["py", "ts", "js", "java", "rs"]:
    path = Path("receipts", name)
    codes = log_for(path)
    direct(name, path, codes)
