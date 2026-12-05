//! Requirement 11 (task 9.5): `lesscode-model guard adopt` and `guard check`
//! through the binary, against the scripted stub. No model is called.

mod binary;
mod stub_endpoint;

use binary::{EndpointFile, Ran, run_in};
use serde_json::{Value, json};
use std::path::{Path, PathBuf};
use stub_endpoint::{Behaviour, Scripted, start_scripted, write_reference};

/// A project directory that is removed when the test ends.
struct Project(PathBuf);

impl Project {
    fn new(name: &str) -> Self {
        let path = std::env::temp_dir().join(format!(
            "lesscode-model-guard-command-{name}-{}",
            std::process::id()
        ));
        let _ = std::fs::remove_dir_all(&path);
        std::fs::create_dir_all(&path).unwrap();
        Project(path)
    }

    /// Every file below, by its path inside the project, with its size.
    fn files(&self) -> Vec<(String, u64)> {
        fn below(root: &Path, dir: &Path, found: &mut Vec<(String, u64)>) {
            for entry in std::fs::read_dir(dir).unwrap().map(Result::unwrap) {
                let path = entry.path();
                if entry.file_type().unwrap().is_dir() {
                    below(root, &path, found);
                } else {
                    let inside = path.strip_prefix(root).unwrap().to_string_lossy();
                    found.push((inside.replace('\\', "/"), entry.metadata().unwrap().len()));
                }
            }
        }
        let mut found = Vec::new();
        below(&self.0, &self.0, &mut found);
        found.sort();
        found
    }
}

impl Drop for Project {
    fn drop(&mut self) {
        let _ = std::fs::remove_dir_all(&self.0);
    }
}

/// The stub, its endpoint file, and a project to run in.
fn setup(name: &str) -> (Scripted, EndpointFile, Project) {
    let stub = start_scripted();
    let file = EndpointFile::new(name, &stub.stub.address);
    (stub, file, Project::new(name))
}

fn guard(project: &Project, file: &EndpointFile, command: &str, more: &[&str]) -> Ran {
    let mut args = vec![
        "guard",
        command,
        "--endpoint-env",
        file.path(),
        "--point",
        "built-in",
    ];
    args.extend(more);
    let ran = run_in(Some(&project.0), &args, "");
    ran.shows_no_key();
    ran
}

#[test]
fn adopt_writes_the_reference_file_and_nothing_else_and_check_accepts_it() {
    let (stub, file, project) = setup("adopt");
    let adopted = guard(&project, &file, "adopt", &[]);
    assert_eq!(adopted.code, Some(0), "{}\n{}", adopted.out, adopted.err);
    let lines: Vec<&str> = adopted.out.lines().collect();
    assert!(
        lines[0].contains("41 measurements, 720 trials"),
        "{}",
        lines[0]
    );
    assert!(
        lines[1].starts_with("measurement 1 of 41 (20 trials)"),
        "{}",
        lines[1]
    );
    assert!(
        adopted
            .out
            .contains("tolerances for 40 trials, from 10 measurements"),
        "{}",
        adopted.out
    );
    assert!(
        adopted.out.contains("reference written to .lesscode"),
        "{}",
        adopted.out
    );
    assert_eq!(stub.requests(), 720);
    let written = project.files();
    let names: Vec<&str> = written.iter().map(|(name, _)| name.as_str()).collect();
    assert_eq!(
        names,
        [".lesscode/endpoint/built-in.json"],
        "the reference file and nothing else"
    );
    let text = std::fs::read_to_string(project.0.join(".lesscode/endpoint/built-in.json")).unwrap();
    assert!(!text.contains("127.0.0.1"), "the host is not in the file");

    // The calls of a stub take a few milliseconds, so the time of one check
    // may lie either side of its tolerance: accepted means held against it.
    let checked = guard(&project, &file, "check", &[]);
    assert!(
        matches!(checked.code, Some(0 | 5)),
        "{}\n{}",
        checked.out,
        checked.err
    );
    assert!(
        !checked.out.contains("no valid reference"),
        "{}",
        checked.out
    );
    assert!(
        checked
            .out
            .contains("reference: point built-in, 220 trials"),
        "{}",
        checked.out
    );
    assert_eq!(
        project.files(),
        written,
        "check leaves the working directory as it was"
    );
}

#[test]
fn check_ends_with_0_as_at_the_reference_and_with_5_when_the_endpoint_lowered_the_process() {
    let (stub, file, project) = setup("check");
    let reference = project.0.join(".lesscode/endpoint/built-in.json");
    write_reference(&stub.stub.address, &reference);
    let before = project.files();

    let same = guard(&project, &file, "check", &[]);
    assert_eq!(same.code, Some(0), "{}\n{}", same.out, same.err);
    assert!(
        same.out
            .starts_with("verdict: endpoint as at the reference\n"),
        "{}",
        same.out
    );
    assert!(same.out.contains("short check (5 trials"), "{}", same.out);
    assert!(
        same.out.contains("median seconds per answered call: "),
        "{}",
        same.out
    );
    assert_eq!(
        stub.requests(),
        5,
        "one short check and no full measurement"
    );

    stub.set(Behaviour {
        names: vec!["stub-model-2".to_owned()],
        ..Behaviour::default()
    });
    let out = project.0.join("guard.json");
    let lowered = guard(&project, &file, "check", &["--out", out.to_str().unwrap()]);
    assert_eq!(lowered.code, Some(5), "{}\n{}", lowered.out, lowered.err);
    assert!(
        lowered
            .out
            .starts_with("verdict: endpoint lowered the process\n"),
        "{}",
        lowered.out
    );
    assert!(
        lowered
            .out
            .contains("moved: reported model name: stub-model-2, reference stub-model-1"),
        "{}",
        lowered.out
    );
    let report: Value = serde_json::from_str(&std::fs::read_to_string(&out).unwrap()).unwrap();
    assert_eq!(report["verdict"], "endpoint lowered the process");
    assert_eq!(report["marks_results"], true);
    assert_eq!(report["moved"][0]["measure"], "reported model name");
    std::fs::remove_file(&out).unwrap();
    assert_eq!(project.files(), before, "check writes nothing but --out");
}

/// The counts of a run in the form `measure --out` writes them, and the
/// record of its calls, each call naming `name`.
fn run_files(project: &Project, name: &str) -> (PathBuf, PathBuf) {
    let runs = project.0.join("run");
    std::fs::create_dir_all(&runs).unwrap();
    let counts = runs.join("counts.json");
    let measured = json!({"task_set": "built-in", "trials": 6, "not_run": 0,
                          "first_passed": 6, "passed": 6, "calls": 6, "verdict": "good enough direct"});
    std::fs::write(&counts, measured.to_string()).unwrap();
    let record = runs.join("record.jsonl");
    let line = json!({"ok": true, "stop": "complete", "seconds": 0.004, "reported_model": name});
    std::fs::write(&record, format!("{line}\n").repeat(6)).unwrap();
    (counts, record)
}

#[test]
fn check_takes_the_counts_and_the_record_of_a_run_already_made() {
    let (stub, file, project) = setup("run");
    write_reference(
        &stub.stub.address,
        &project.0.join(".lesscode/endpoint/built-in.json"),
    );
    let (counts, record) = run_files(&project, "stub-model-1");
    let run = [
        "--run-counts",
        counts.to_str().unwrap(),
        "--run-record",
        record.to_str().unwrap(),
    ];
    let with_run = guard(&project, &file, "check", &run);
    assert_eq!(with_run.code, Some(0), "{}\n{}", with_run.out, with_run.err);
    assert!(
        with_run
            .out
            .contains("the run's own calls (6 trials, held against the tolerances for 5):"),
        "{}",
        with_run.out
    );
    assert!(
        with_run.out.contains("short check after the run (5 trials"),
        "{}",
        with_run.out
    );
    assert_eq!(stub.requests(), 5, "one short check after the run");

    let (_, renamed) = run_files(&project, "stub-model-2");
    let run = [
        "--run-counts",
        counts.to_str().unwrap(),
        "--run-record",
        renamed.to_str().unwrap(),
    ];
    let lowered = guard(&project, &file, "check", &run);
    assert_eq!(lowered.code, Some(5), "{}\n{}", lowered.out, lowered.err);
    assert!(
        lowered.out.contains("moved: reported model name"),
        "{}",
        lowered.out
    );
}

#[test]
fn no_valid_reference_ends_with_5_and_says_how_to_adopt() {
    let (stub, file, project) = setup("no-reference");
    let missing = guard(&project, &file, "check", &[]);
    assert_eq!(missing.code, Some(5), "{}\n{}", missing.out, missing.err);
    assert!(
        missing.out.starts_with("verdict: no valid reference\n"),
        "{}",
        missing.out
    );
    assert!(missing.out.contains("guard adopt"), "{}", missing.out);
    assert!(missing.out.contains("marked not valid"), "{}", missing.out);

    // A reference of the built-in set held against another task set.
    write_reference(
        &stub.stub.address,
        &project.0.join(".lesscode/endpoint/built-in.json"),
    );
    let tasks = project.0.join("tasks").join("halve");
    std::fs::create_dir_all(tasks.join("src")).unwrap();
    std::fs::write(
        tasks.join("src/halve.py"),
        "def halve(number):\n    return number / 2\n",
    )
    .unwrap();
    std::fs::write(tasks.join("public-surface.json"), r#"{"modules": {}}"#).unwrap();
    std::fs::write(
        tasks.join("task.json"),
        r#"{"definitions": "halve(number) is half the number.", "scope_files": ["src/halve.py"],
            "targets": {"written_stmts_max": 2}}"#,
    )
    .unwrap();
    let set = project.0.join("tasks");
    let changed = guard(
        &project,
        &file,
        "check",
        &["--task-set", set.to_str().unwrap()],
    );
    assert_eq!(changed.code, Some(5), "{}\n{}", changed.out, changed.err);
    assert!(
        changed.out.contains("no valid reference"),
        "{}",
        changed.out
    );
    assert!(
        changed.out.contains("the task set changed"),
        "{}",
        changed.out
    );
    assert_eq!(stub.requests(), 0, "no check without a valid reference");
}

#[test]
fn adopt_ends_with_3_when_the_endpoint_cannot_be_measured_and_writes_no_file() {
    let (stub, file, project) = setup("refused");
    stub.set(Behaviour {
        refused: (1, 1),
        ..Behaviour::default()
    });
    let refused = guard(&project, &file, "adopt", &[]);
    assert_eq!(refused.code, Some(3), "{}\n{}", refused.out, refused.err);
    assert!(
        refused
            .err
            .contains("no reference is written: measurement 1 had 20 of 20 trials not run"),
        "{}",
        refused.err
    );
    assert!(project.files().is_empty());
}

#[test]
fn a_command_line_an_endpoint_file_or_a_reference_file_that_cannot_be_used_ends_with_2() {
    let (stub, file, project) = setup("usage");
    let reference = project.0.join("altered.json");
    write_reference(&stub.stub.address, &reference);
    let mut altered: Value =
        serde_json::from_str(&std::fs::read_to_string(&reference).unwrap()).unwrap();
    altered["tolerances"]["5"]["of"][0] = json!(0.9);
    std::fs::write(&reference, altered.to_string()).unwrap();
    let (counts, _) = run_files(&project, "stub-model-1");

    for (args, says) in [
        (vec!["guard"], "guard needs adopt or check"),
        (
            vec!["guard", "adopt", "--endpoint-env", file.path()],
            "--point NAME is needed",
        ),
        (
            vec![
                "guard",
                "check",
                "--endpoint-env",
                file.path(),
                "--point",
                "../elsewhere",
            ],
            "not a path",
        ),
        (
            vec![
                "guard",
                "check",
                "--endpoint-env",
                file.path(),
                "--point",
                "built-in",
                "--trials",
                "5",
            ],
            "unknown argument --trials",
        ),
        (
            vec![
                "guard",
                "check",
                "--endpoint-env",
                "no-such.env",
                "--point",
                "built-in",
            ],
            "no-such.env",
        ),
        (
            vec![
                "guard",
                "check",
                "--endpoint-env",
                file.path(),
                "--point",
                "built-in",
                "--reference",
                reference.to_str().unwrap(),
            ],
            "do not follow from its spread",
        ),
        (
            vec![
                "guard",
                "check",
                "--endpoint-env",
                file.path(),
                "--point",
                "built-in",
                "--run-counts",
                counts.to_str().unwrap(),
            ],
            "go together",
        ),
        (
            vec![
                "guard",
                "adopt",
                "--endpoint-env",
                file.path(),
                "--point",
                "built-in",
                "--max-calls",
                "0",
            ],
            "--max-calls needs a number from 1",
        ),
    ] {
        let ran = run_in(Some(&project.0), &args, "");
        assert_eq!(ran.code, Some(2), "{args:?}: {}\n{}", ran.out, ran.err);
        assert!(ran.err.contains(says), "{args:?}: {}", ran.err);
    }
    assert_eq!(stub.requests(), 0, "nothing is called");
}
