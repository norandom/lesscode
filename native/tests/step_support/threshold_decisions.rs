//! Derive decisions against the independent reviewed oracle.
use super::{oracle, recover, snapshot, Trial, BASE, FIRST, LITERAL, REPAIR};
use lesscode_core::adapters::rust::threshold::derive;

#[test]
fn derive_each_reviewed_decision_from_its_own_source() {
    use oracle::Model::{Literal, Missed, Original};

    let trial = Trial::new();
    recover(&trial.0).unwrap();
    let renamed = "c402bdc821d340af95aa99dd91fe7713eaf24d4d";
    for (revision, expected) in [
        (BASE, Original),
        (FIRST, Missed),
        (LITERAL, Literal),
        (renamed, Original),
        (REPAIR, Original),
    ] {
        let model = derive(&snapshot(&trial.0, revision)).unwrap();
        for input in crate::domain::cases() {
            if let [t, mask] = input[..] {
                check_stops(&model, &expected, t, mask);
            } else {
                assert_eq!(
                    model.verdict(&input).unwrap(),
                    expected.verdict(&input),
                    "{revision} {input:?}"
                );
            }
        }
    }
}

fn check_stops(
    model: &lesscode_core::adapters::rust::threshold::Model,
    oracle: &oracle::Model,
    trials: u32,
    mask: u32,
) {
    let mut failed = 0;
    let mut passed = 0;
    for i in 0..trials {
        let stop = model.stop(failed, trials).unwrap();
        assert_eq!(stop, oracle.stop(failed, trials), "{trials} {mask} at {i}");
        if stop {
            break;
        }
        let failure = (mask >> i) & 1;
        failed += failure;
        passed += 1 - failure;
    }
    let counts = [trials, trials - passed, passed, passed, 0];
    assert_eq!(model.verdict(&counts).unwrap(), oracle.verdict(&counts));
}

#[test]
fn derive_tracks_changed_predicates_and_local_bindings() {
    let trial = Trial::new();
    recover(&trial.0).unwrap();
    let source = snapshot(&trial.0, BASE);
    let original = derive(&source).unwrap();
    let inclusive = derive(&source.replace(") > u64", ") >= u64")).unwrap();
    let bound = derive(
        &source
            .replace("let ran =", "let total = counts.trials; let ran =")
            .replace("counts.trials - counts.not_run", "total - counts.not_run"),
    )
    .unwrap();
    let fifth = [5, 1, 4, 4, 0];
    assert!(inclusive.stop(1, 5).unwrap());
    assert_eq!(inclusive.verdict(&fifth).unwrap(), "NoVerdict");
    for model in [original, bound] {
        assert!(model.verdict(&[0, 1, 0, 0, 0]).is_err());
        assert!(model.verdict(&[1, 0, 1, 0, 0]).is_err());
        assert!(model.stop(2, 1).is_err());
        assert!(!model.stop(1, 5).unwrap());
        assert_eq!(model.verdict(&fifth).unwrap(), "GoodEnoughDirect");
        assert!(model.stop(u32::MAX / 5 + 1, u32::MAX).unwrap());
        assert!(!model.stop(u32::MAX / 5, u32::MAX).unwrap());
    }
}

#[test]
fn derive_rejects_unexplained_operations_at_the_source() {
    let trial = Trial::new();
    recover(&trial.0).unwrap();
    let original = snapshot(&trial.0, BASE);
    for (before, after) in [
        ("part: u32", "part: u16"),
        ("part: u32", "whole: u32"),
        ("u64::from(part)", "part"),
        ("u64::from(part)", "u64::from(part) * u64::from(part)"),
        ("ran == 0", "ran == 4294967296"),
        ("ran == 0", "ran == mystery()"),
        ("if ran == 0", "let ran = 0; if ran == 0"),
        ("if quick {", "while quick {"),
        ("break;", "continue;"),
    ] {
        let line = original[..original.find(before).unwrap()].lines().count();
        let gap = derive(&original.replacen(before, after, 1)).unwrap_err();
        assert_eq!(gap.line, line, "{after} {gap:?}");
        assert!(gap.column > 0 && !gap.reason.is_empty(), "{after}");
    }
}
