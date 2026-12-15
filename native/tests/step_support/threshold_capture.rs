//! Compare a real diagnostic-only edit to the independent R289 archive.
use super::{build, effects, reviewed_domain, snapshot, BASE};
use lesscode_core::adapters::rust::threshold::effects::Record;
use lesscode_core::step::comparison::Arm;
use std::fs;

#[test]
#[ignore = "requires the locked offline Rust project toolchain on Linux x64"]
fn diagnostic_capture_follows_the_commit_and_preserves_every_record() {
    let trial = effects::project();
    let repo = trial.0.join("repo");
    let reviewed = trial.0.join("reviewed");
    let call = fs::read_to_string(reviewed.join("a/call.rev")).unwrap();
    let source = repo.join("src/measure.rs");
    fs::write(&source, snapshot(&trial.0, call.trim())).unwrap();
    let revision = build::commit(&repo);
    // The dirty working copy no longer emits the diagnostic.
    fs::write(source, snapshot(&trial.0, BASE)).unwrap();

    let inputs = reviewed_domain(&reviewed);
    let arm = Arm::build(&repo, &revision).unwrap();
    let rows = arm.capture(&inputs).unwrap();
    let archive = reviewed.join("out/call");
    let stdout = fs::read_to_string(archive.join("base.jsonl")).unwrap();
    let diagnostic = fs::read(archive.join("output-step.stderr")).unwrap();
    assert_eq!(diagnostic, b"observed\nobserved\nobserved\n");
    assert_eq!(rows.len(), inputs.len());
    assert_eq!(stdout.lines().count(), rows.len());
    for (i, (actual, line)) in rows.iter().zip(stdout.lines()).enumerate() {
        let expected = Record::decode(line.as_bytes(), &diagnostic).unwrap();
        assert_eq!(actual, &expected, "input {i} {:?}", inputs[i]);
    }
}
