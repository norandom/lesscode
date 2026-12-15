"""Generate the frozen edits outside the checker mount."""
from pathlib import Path
import sys

out = Path(sys.argv[1])
out.mkdir()
original = Path(sys.argv[2]).read_text()
a = original.index("/// Whether `part`")
b = original.index("/// The verdict for the counts.")
kernel = """/// Compare the exact share of trials to a threshold, without rounding.
fn compare_share(part: u32, whole: u32, share: (u32, u32)) -> std::cmp::Ordering {
    (u64::from(part) * u64::from(share.1)).cmp(&(u64::from(whole) * u64::from(share.0)))
}

"""
clean = original[:a] + kernel + original[b:]
for rule, arg in [("above", "counts.not_run, counts.trials, NOT_RUN_AT_MOST"),
                  ("above", "counts.passed, ran, QUICK_NOT_ABOVE"),
                  ("above", "failed, trials, NOT_RUN_AT_MOST"),
                  ("at_least", "counts.first_passed, ran, DIRECT"),
                  ("at_least", "counts.passed, ran, WITH_REPAIRS")]:
    before = f"{rule}({arg})"
    assert clean.count(before) == 1
    test = "is_gt" if rule == "above" else "is_ge"
    clean = clean.replace(before, f"compare_share({arg}).{test}()")
(out / "clean.rs").write_text(clean)
(out / "literal.rs").write_text(clean.replace("ran == 0", "ran == 1"))
(out / "fault.rs").write_text(clean.replace("ran == 0", "ran <= 1"))
(out / "rename.rs").write_text(clean.replace("compare_share", "compare_ratio").replace("part)", "portion)").replace("part: u32, whole: u32, share:", "portion: u32, whole: u32, share:").replace("f64::from(portion)", "f64::from(part)"))
for name, edit in {
    "write": "let mut spare = 0; spare += 1; let _ = spare;",
    "call": 'eprintln!("observed");',
    "branch": "if quick && ran > counts.trials { std::hint::black_box(ran); }",
    "early": "return Verdict::Undecided;",
}.items():
    anchor = "    if ran == 0"
    assert clean.count(anchor) == 1
    (out / (name + ".rs")).write_text(clean.replace(anchor, "    " + edit + "\n" + anchor))
