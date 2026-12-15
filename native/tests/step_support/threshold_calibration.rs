//! Compiled R289 controls. The expected differences come from the frozen
//! output sets and the independent diagnostic witness, never the model.
use super::{build::commit, effects::project, snapshot, LITERAL, REPAIR};
use lesscode_core::step::comparison::{calibrate, enumerate, Enumeration};
use std::fs;

fn replay(name: &str) -> (Enumeration, Vec<usize>) {
    let trial = project();
    let repo = trial.0.join("repo");
    let reviewed = trial.0.join("reviewed");
    let base = commit(&repo);
    let revision = match name {
        "literal" => LITERAL.to_owned(),
        "repair" => REPAIR.to_owned(),
        _ => fs::read_to_string(reviewed.join(format!("a/{name}.rev"))).unwrap(),
    };
    let source = snapshot(&trial.0, revision.trim());
    fs::write(repo.join("src/measure.rs"), source).unwrap();
    let candidate = commit(&repo);
    let run = enumerate(&repo, &base, &candidate).unwrap();
    let dir = reviewed.join("out").join(name);
    let bytes = fs::read(dir.join("differences.json")).unwrap();
    let mut expected: Vec<usize> = serde_json::from_slice(&bytes).unwrap();
    if name == "call" {
        // The archive compares stdout and records the stderr witness separately.
        assert!(expected.is_empty());
        let stderr = fs::read(dir.join("output-step.stderr")).unwrap();
        assert_eq!(stderr, b"observed\nobserved\nobserved\n");
        assert!(run.candidate().records().iter().all(|r| r.stderr == stderr));
        expected.extend(0..4109);
    }
    (run, expected)
}

fn modeled(name: &str) {
    let (run, expected) = replay(name);
    let checked = calibrate(&run);
    assert_eq!(checked.original().refusal(), None);
    assert_eq!(checked.candidate().refusal(), None);
    assert_eq!(checked.original().predictions(), run.original().records());
    assert_eq!(checked.candidate().predictions(), run.candidate().records());
    assert!(checked.complete());
    assert_eq!(checked.differences(), expected);
    if name == "literal" {
        assert_eq!(expected.len(), 10);
        assert_eq!(checked.first().unwrap().index, 0);
        assert_eq!(run.cases()[5].input(), &[1, 0, 0, 1, 1]);
        let exit = |record| serde_json::to_value(record).unwrap()["output"][2].clone();
        assert_eq!(exit(&run.original().records()[5]), 0);
        assert_eq!(exit(&run.candidate().records()[5]), 3);
    } else {
        assert!(checked.first().is_none());
    }
}

fn unsupported(name: &str) {
    let (run, expected) = replay(name);
    let checked = calibrate(&run);
    assert!(!checked.complete());
    assert_eq!(checked.original().predictions(), run.original().records());
    let gap = checked.candidate().refusal().unwrap();
    assert!(gap.contains("src/measure.rs:103"), "{gap}");
    assert_eq!(checked.differences(), expected);
    if expected.is_empty() {
        assert!(checked.first().is_none());
        return;
    }
    let first = checked.first().unwrap();
    assert_eq!(first.index, 0);
    assert_eq!(first.case.input(), &[0; 5]);
    assert_eq!(first.original, &run.original().records()[0]);
    assert_eq!(first.candidate, &run.candidate().records()[0]);
    if name == "call" {
        assert_eq!(first.observation, "stderr");
        assert_eq!(expected.len(), 4109);
    } else {
        assert_eq!(expected.len(), 3279);
        // A second, independent refusal cannot erase the captured failure.
        let file = run.original().arm().source().join("src/measure.rs");
        fs::write(file, "changed after execution").unwrap();
        let changed = calibrate(&run);
        assert!(!changed.complete());
        let reason = changed.original().refusal().unwrap();
        assert!(
            reason.contains("committed observer inputs changed"),
            "{reason}"
        );
        assert_eq!(changed.candidate().refusal(), Some(gap));
        assert_eq!(changed.differences(), expected);
    }
}

#[test]
#[ignore = "requires the locked offline Rust project toolchain"]
fn calibrate_repaired_thresholds() {
    modeled("repair");
}

#[test]
#[ignore = "requires the locked offline Rust project toolchain"]
fn calibrate_renamed_helper() {
    modeled("rename");
}

#[test]
#[ignore = "requires the locked offline Rust project toolchain"]
fn preserve_literal_fault_despite_correct_predictions() {
    modeled("literal");
}

#[test]
#[ignore = "requires the locked offline Rust project toolchain"]
fn preserve_stderr_and_coverage_gap() {
    unsupported("call");
}

#[test]
#[ignore = "requires the locked offline Rust project toolchain"]
fn preserve_early_return_and_coverage_gap() {
    unsupported("early");
}

#[test]
#[ignore = "requires the locked offline Rust project toolchain"]
fn withhold_for_unreachable_branch_despite_matching_outputs() {
    unsupported("branch");
}

#[test]
#[ignore = "requires the locked offline Rust project toolchain"]
fn withhold_for_unmodeled_write_despite_matching_outputs() {
    unsupported("write");
}
