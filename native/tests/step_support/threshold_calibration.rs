//! Compiled R289 controls. The expected differences come from the frozen
//! output sets and the independent diagnostic witness, never the model.
use super::{build::commit, effects::project, snapshot, Trial, LITERAL, REPAIR};
use lesscode_core::step::comparison::{calibrate, enumerate, Enumeration, Outcome};
use std::fs;

fn replay(name: &str) -> (Trial, Enumeration, Vec<usize>) {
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
    (trial, run, expected)
}

fn modeled(name: &str) {
    let (_trial, run, expected) = replay(name);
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
    let (trial, run, expected) = replay(name);
    let checked = calibrate(&run);
    assert!(!checked.complete());
    let out = trial.0.join("withheld");
    let error = checked
        .solve(std::path::Path::new("/absent"), &out)
        .unwrap_err();
    assert!(error.contains("incomplete model coverage"));
    assert!(!out.exists());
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

#[test]
#[ignore = "requires SG56_Z3 and the locked offline Rust project toolchain"]
fn solve_literal_and_replay_the_assignment() {
    let (trial, run, differences) = replay("literal");
    let checked = calibrate(&run);
    let out = trial.0.join("exchange");
    let answer = checked.solve(&z3(), &out).unwrap();
    check_exchange(&trial, "literal", &answer);
    let Outcome::Sat { first, witness } = answer.outcome else {
        panic!("expected SAT")
    };
    assert!(differences.contains(&witness.difference.index));
    assert_eq!(witness.difference.observation, "verdict");
    assert_eq!(first.difference.index, differences[0]);
    assert_eq!(first.difference.case.input(), &[0; 5]);
    assert!(first.locations[0].starts_with("src/measure.rs:109:"));
    let index = witness.difference.index;
    assert_eq!(
        witness.consumed,
        [
            run.original().consumed()[index],
            run.candidate().consumed()[index]
        ]
    );
    assert_eq!(witness.replay[0], run.original().records()[index]);
    assert_eq!(witness.replay[1], run.candidate().records()[index]);
    assert_eq!(witness.difference.case, &run.cases()[index]);
    let reply = fs::read_to_string(out.join("assignment.txt")).unwrap();
    assert_eq!(reply, format!("sat\n((history {index}))\n"));
    assert!(checked.solve(&z3(), &out).is_err());
    eprintln!(
        "SAT history {index}, input {:?}, sites {:?}",
        witness.difference.case, witness.locations
    );
}

fn z3() -> std::path::PathBuf {
    std::env::var_os("SG56_Z3").unwrap().into()
}

fn check_exchange(
    trial: &Trial,
    name: &str,
    result: &lesscode_core::step::comparison::Solution<'_>,
) {
    let out = trial.0.join("exchange");
    let archived = trial.0.join("reviewed/out").join(name);
    let read = |file| fs::read(out.join(file)).unwrap();
    let reference = |file| fs::read(archived.join(file)).unwrap();
    assert_eq!(result.inputs, 4109);
    assert_eq!(read("solution.json"), serde_json::to_vec(result).unwrap());
    assert_eq!(read("difference.txt"), reference("query.out"));
    assert!(read("difference.smt2") == reference("query.smt2"));
    if matches!(result.outcome, Outcome::Sat { .. }) {
        assert!(read("assignment.smt2") == reference("witness.smt2"));
    } else {
        assert!(!out.join("assignment.smt2").exists());
    }
    let receipt: serde_json::Value =
        serde_json::from_slice(&read("difference.command.json")).unwrap();
    assert_eq!(receipt["limit_seconds"], 10);
    assert_eq!(receipt["sha256"], result.solver.sha256);
    assert_eq!(receipt["exit"], 0);
    assert_eq!(receipt["timed_out"], false);
}

#[test]
#[ignore = "requires SG56_Z3 and the locked offline Rust project toolchain"]
fn solve_repair_only_with_complete_evidence() {
    let (trial, run, differences) = replay("repair");
    assert!(differences.is_empty());
    let checked = calibrate(&run);
    let out = trial.0.join("exchange");
    let answer = checked.solve(&z3(), &out).unwrap();
    check_exchange(&trial, "repair", &answer);
    assert!(matches!(answer.outcome, Outcome::BoundedUnsat));
    let bytes = fs::read(out.join("calibration.json")).unwrap();
    assert!(bytes == serde_json::to_vec(&checked).unwrap());
    fs::write(
        run.repeat().arm().source().join("src/measure.rs"),
        "changed",
    )
    .unwrap();
    let retry = trial.0.join("retry");
    let error = checked.solve(&z3(), &retry).unwrap_err();
    assert!(
        error.contains("committed observer inputs changed"),
        "{error}"
    );
    assert!(!retry.exists());
}

#[test]
#[ignore = "requires SG56_Z3 and the locked offline Rust project toolchain"]
fn solve_changed_loop_guard_keeps_scheduled_and_consumed_history() {
    let trial = project();
    let repo = trial.0.join("repo");
    let base = commit(&repo);
    let file = repo.join("src/measure.rs");
    let source = fs::read_to_string(&file).unwrap();
    fs::write(file, source.replace("above(failed,", "at_least(failed,")).unwrap();
    let run = enumerate(&repo, &base, &commit(&repo)).unwrap();
    let answer = calibrate(&run)
        .solve(&z3(), &trial.0.join("exchange"))
        .unwrap();
    let Outcome::Sat { first, witness } = answer.outcome else {
        panic!("expected a changed stop")
    };
    for w in [first, witness] {
        let case = &w.difference;
        let [scheduled, mask] = *case.case.input() else {
            panic!("expected a script")
        };
        assert_eq!(scheduled, 5);
        assert_eq!(case.observation, "stop");
        assert!(w
            .locations
            .iter()
            .all(|site| site.starts_with("src/measure.rs:151:")));
        let used = w.consumed.map(Option::unwrap);
        assert!(used[0][0] > used[1][0]);
        assert_eq!(case.event, Some(used[1][0] as usize));
        for [calls, prefix] in used {
            assert_eq!(prefix, mask & ((1 << calls) - 1));
        }
        eprintln!(
            "history {:?}, consumed {used:?}, event {:?}",
            case.case, case.event
        );
    }
}
