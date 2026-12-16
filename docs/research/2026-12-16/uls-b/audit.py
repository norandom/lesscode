"""Offline cross-check of the frozen cases, run from the extraction root."""
from pathlib import Path
import sys

if not __debug__:
    sys.exit("assertions required")
root = Path("results")
samples = list(root.glob("*-sample"))
challenges = list(root.glob("*-challenge"))
assert len(samples) == 42 and len(challenges) == 5
assert max((p / "end").read_text() for p in samples) < min(
    (p / "start").read_text() for p in challenges)


def receipt(lang, arm, kind="arms", mode="sample"):
    path = root / f"{lang}-{arm}-{kind}-{mode}"
    assert (path / "status").read_text() == "0\n", path
    assert (path / "start").read_text() < (path / "end").read_text(), path
    return tuple((path / name).read_text().splitlines() for name in ("out", "err"))


def compare(left, right):
    if not left or not right or len(left) != len(right):
        return "incomplete"
    return "equal" if left == right else "different"


def witness(lang, arm, out, trace):
    omitted = arm == "fault"
    if lang == "py":
        assert out[1] == "return 7" and out[3] == "start 0 3"
        assert out[4] == "BadSignature No b'.' found in value"
        cursor = 0 if omitted else 3
        assert out[5] == f"cursor {cursor}"
        assert trace[-2] == f"signer.py 244 unsign {cursor}"
        assert f"encoding.py 11 want_bytes {cursor}" in trace
        return out[4:6]
    if lang in {"ts", "js"}:
        assert "/src/rng.js:" in trace[2] and "/src/v4.js:" in trace[3]
        expected = ["0"] * 16
        if not omitted:
            expected[6], expected[8] = "64", "128"
        assert out[0].split() == ["direct", *expected]
        assert out[2].split() == ["return", "true", *expected]
        assert out[7].split() == ["dispatch", *expected]
        assert out[4] == "before 0 0"
        assert out[5].startswith("RangeError " if lang == "ts" else "TypeError ")
        assert out[6].split()[:3] == (["after", "0", "0"] if omitted else ["after", "64", "128"])
        steps = [x for x in trace if x.startswith(("write ", "buffer"))]
        assert steps == (["buffer"] if omitted else ["write 6 64", "write 8 128", "buffer"]) * 4
        return out[5:7]
    if lang == "java":
        pos, line = (4 if omitted else 5), (0 if arm == "line" else 1)
        assert out[:2] == ["first a", "before position 2"] and out[5] == "record b"
        assert out[2] == out[8] and "IOException" in out[2] and "EOF reached" in out[2]
        assert out[3] == f"after position {pos}" and out[9] == f"after line {line}"
        assert trace[-2:] == trace[4:6] == [f"read -1 {pos} {line}", "strict EOF"]
        return out[8:10] if arm == "line" else out[2:4]
    assert out[1] == "Ok(())" and out[3:5] == ["before 0", "Err(DataTooLong)"]
    assert out[5] == ("after 0 []" if omitted else "after 1 [128]")
    assert trace[-2:] == ["Mode::length_bits_count", f"length check {int(not omitted)} 3"]
    return out[4:6]


for lang in ["py", "ts", "js", "java", "rs"]:
    original, _ = receipt(lang, "base")
    _, events = receipt(lang, "base", "trace")
    for arm in ["base", "equivalent", "restored", "fault"] + (["line"] if lang == "java" else []):
        path = root / f"{lang}-{arm}-arms-sample"
        if lang == "ts":
            resolution = (path / "resolution").read_text()
            assert "'./rng.js' was successfully resolved to '/results/work/src/rng.ts'" in resolution
            emitted = (path / "work/emitted/src/v4.js").read_text()
            assert "import rng from './rng.js'" in emitted and "Version4Options" not in emitted
        elif lang == "java":
            bytecode = (path / "bytecode").read_text()
            for method in ["read:()I", "read:([CII)I", "getCurrentLineNumber:()J"]:
                assert "ExtendedBufferedReader." + method in bytecode
        elif lang == "rs":
            assert "Mode::length_bits_count(copy _2" in (path / "mir").read_text()
        out, _ = receipt(lang, arm)
        observed, trace = receipt(lang, arm, "trace")
        assert compare(out, observed) == "equal"
        pair = witness(lang, arm, out, trace)
        if arm in {"equivalent", "restored"}:
            assert compare(original, out) == compare(events, trace) == "equal"
        if arm in {"fault", "line"}:
            ref = original[8:10] if arm == "line" else witness(lang, "base", original, events)
            assert compare(ref, pair) == "different" and ref[0] == pair[0]
            assert compare(ref, ref[::-1]) == "different"
            assert compare(ref, ref[:1]) == "incomplete"
            print(lang, arm, *ref, "=>", pair[1], sep="\t")
    expanded, _ = receipt(lang, "base", "arms", "challenge")
    assert expanded[:len(original)] == original
    extra = expanded[len(original):]
    if lang in {"js", "ts"}:
        assert extra == ["dispatch 1 1 1 1 1 1 65 1 129 1 1 1 1 1 1 1"]
    elif lang == "py":
        assert extra == ["start 0 3", "return 7", "cursor 3"]
    elif lang == "java":
        assert extra == ["before line 0", "java.io.IOException: reader failed", "after line 0"]
    else:
        assert extra == ["before 0", "Err(UnsupportedCharacterSet)", "after 0 []"]
    print(lang, "challenge", *extra, sep="\t")
