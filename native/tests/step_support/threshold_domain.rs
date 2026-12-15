//! An independent corpus and records recovered from the reviewed archive.
use super::{build::commit, effects::project, snapshot, LITERAL};
use lesscode_core::adapters::rust::threshold::effects::Record;
use lesscode_core::step::comparison::{enumerate, reviewed_cases, Case, Replay};
use std::fs;
use std::path::Path;

#[test]
fn reviewed_input_order_matches_all_three_partitions() {
    let cases = reviewed_cases().unwrap();
    let inputs: Vec<_> = cases.iter().map(Case::input).collect();
    assert_eq!(inputs, crate::domain::cases());
    assert_eq!(inputs.len(), 4109);
    assert_eq!(
        inputs
            .iter()
            .collect::<std::collections::BTreeSet<_>>()
            .len(),
        inputs.len()
    );
    assert_eq!(
        cases[3982],
        Case::Script {
            word: [0, 0],
            initial_requests: 0
        }
    );
}

fn match_archive(dir: &Path, side: &str, replay: &Replay) {
    let records = fs::read_to_string(dir.join(format!("{side}.jsonl"))).unwrap();
    let diagnostics = fs::read(dir.join(format!("{side}.stderr"))).unwrap();
    assert!(diagnostics.is_empty());
    assert_eq!(records.lines().count(), 4109);
    assert_eq!(replay.records().len(), 4109);
    for (index, line) in records.lines().enumerate() {
        let expected = Record::decode(line.as_bytes(), &diagnostics).unwrap();
        assert_eq!(replay.records()[index], expected, "index {index}");
    }
}

#[test]
#[ignore = "requires Rust 1.98.1 and the locked SG56 crates in the offline cache"]
fn repeat_original_and_literal_fault_over_the_entire_archive() {
    let trial = project();
    let repo = trial.0.join("repo");
    let base = commit(&repo);
    let source = repo.join("src/measure.rs");
    fs::write(&source, snapshot(&trial.0, LITERAL)).unwrap();
    let candidate = commit(&repo);
    fs::write(source, "dirty checkout").unwrap();
    let result = enumerate(&repo, &base, &candidate).unwrap();
    let (a, b, c) = (result.original(), result.repeat(), result.candidate());
    assert_eq!(a.arm().identity().revision, base);
    assert_eq!(b.arm().identity().revision, base);
    assert_eq!(c.arm().identity().revision, candidate);
    assert_ne!(a.arm().source(), b.arm().source());
    assert_ne!(a.arm().source(), c.arm().source());
    assert_eq!(a.arm().identity().inputs, b.arm().identity().inputs);
    assert_ne!(a.arm().identity().inputs, c.arm().identity().inputs);
    assert_eq!(
        result.cases().iter().map(Case::input).collect::<Vec<_>>(),
        crate::domain::cases()
    );
    let dir = trial.0.join("reviewed/out/literal");
    match_archive(&dir, "base", a);
    match_archive(&dir, "base", b);
    match_archive(&dir, "step", c);
    let evidence = serde_json::to_value(&result).unwrap();
    assert_eq!(evidence["method"], "enumeration");
    assert_eq!(evidence["mutation_credit"], false);
    assert_eq!(evidence["search_credit"], false);
    assert_eq!(evidence["original"]["identity"]["revision"], base);
    assert_eq!(evidence["cases"][3982]["Script"]["initial_requests"], 0);
    assert_eq!(
        evidence["original"]["consumed"][3982],
        serde_json::json!([0, 0])
    );
    for run in [a, b, c] {
        run.arm().verify_source().unwrap();
        assert_eq!(run.consumed()[0], None);
        assert_eq!(run.consumed()[3982], Some([0, 0]));
        assert_eq!(run.consumed().last(), Some(&Some([2, 3])));
    }
    assert_eq!(result.cases().last().unwrap().input(), &[6, 63]);
    fs::write(a.arm().source().join("src/measure.rs"), "changed").unwrap();
    assert!(a.arm().verify_source().is_err());
}
