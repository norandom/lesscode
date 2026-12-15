//! Commit the reviewed projection alongside the recovered specimen.
use super::{effects::project, run};
use lesscode_core::adapters::rust::threshold::effects::Record;
use lesscode_core::step::comparison::{Arm, Failure};
use std::fs;
use std::path::Path;
use std::process::Command;

pub(super) fn commit(repo: &Path) -> String {
    let git = |args: &[&str]| run(Command::new("git").current_dir(repo).args(args)).unwrap();
    git(&["add", "-A"]);
    git(&[
        "-c",
        "user.name=SG56",
        "-c",
        "user.email=trial@example.org",
        "commit",
        "-qm",
        "Include reviewed projection",
    ]);
    git(&["rev-parse", "HEAD"]).trim().to_owned()
}

#[test]
fn build_refuses_unreviewed_committed_inputs() {
    let trial = project();
    let repo = trial.0.join("repo");
    for path in [
        "src/main.rs",
        "Cargo.lock",
        "Cargo.toml",
        "review/project.rs",
        "build.rs",
    ] {
        let file = repo.join(path);
        let original = fs::read(&file);
        fs::write(&file, "altered").unwrap();
        let rev = commit(&repo);
        let result = Arm::build(&repo, &rev);
        assert!(
            matches!(result, Err(Failure::Input(ref why)) if why.contains(path)),
            "{result:?}"
        );
        match original {
            Ok(bytes) => fs::write(file, bytes).unwrap(),
            Err(_) => fs::remove_file(file).unwrap(),
        }
    }
}

#[test]
#[ignore = "requires Rust 1.98.1 and the locked SG56 crates in the offline cache"]
fn repeated_build_uses_committed_bytes_and_detects_replacement() {
    let trial = project();
    let repo = trial.0.join("repo");
    let rev = commit(&repo);
    fs::write(repo.join("src/measure.rs"), "dirty working tree").unwrap();
    let original = Arm::build(&repo, "HEAD").unwrap();
    let repeat = Arm::build(&repo, &rev).unwrap();
    assert_ne!(original.source(), repeat.source());
    assert_eq!(original.identity().revision, rev);
    assert_eq!(original.identity().inputs.len(), 11);
    assert_eq!(original.identity().inputs, repeat.identity().inputs);
    assert_eq!(original.identity().observer, "trial-counts-v1");
    assert!(original.identity().rustc.starts_with("rustc 1.98.1 "));
    assert!(original.identity().cargo.starts_with("cargo 1.98.1 "));
    assert!(original.identity().flags.contains(&"--locked"));
    assert!(original.identity().flags.contains(&"--offline"));
    assert_eq!(original.identity().dependencies.len(), 11);
    assert_eq!(
        original.identity().dependencies,
        repeat.identity().dependencies
    );
    assert_eq!(original.identity().executable_sha256.len(), 64);
    original.verify().unwrap();
    let inputs = [vec![1, 0, 0, 1, 1], vec![6, 4], vec![2, 0, 2, 2, 0]];
    let records = original.capture(&inputs).unwrap();
    assert_eq!(records, repeat.capture(&inputs).unwrap());
    assert_eq!(records, original.capture(&inputs).unwrap());
    for (input, record) in inputs.iter().zip(records) {
        let expected = crate::domain::predict(&super::oracle::Model::Original, input);
        assert_eq!(
            record,
            Record::decode(expected.to_string().as_bytes(), &[]).unwrap()
        );
    }
    let exe = original
        .source()
        .parent()
        .unwrap()
        .join("target/debug/lesscode-model");
    fs::copy("/bin/true", exe).unwrap();
    assert!(matches!(
        original.capture(&inputs),
        Err(Failure::Substitution(_))
    ));
    fs::write(repeat.source().join("src/measure.rs"), "changed source").unwrap();
    assert!(matches!(repeat.verify(), Err(Failure::Input(_))));
}

#[test]
#[ignore = "requires Rust 1.98.1 and the locked SG56 crates in the offline cache"]
fn invalid_rust_is_a_project_build_failure() {
    let trial = project();
    let repo = trial.0.join("repo");
    fs::write(repo.join("src/measure.rs"), "invalid syntax").unwrap();
    let rev = commit(&repo);
    let result = Arm::build(&repo, &rev);
    assert!(
        matches!(result, Err(Failure::Project(ref why)) if why.contains("measure.rs")),
        "{result:?}"
    );
}
