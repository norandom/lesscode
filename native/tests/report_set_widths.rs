//! One report at three widths through `step set` (`.kiro/specs/report-set`, task 6.4): across the
//! projects, one project, and one refactoring, each from the same inputs and each with its page.
//! The example's inputs come with task 8.1; here the fixture inputs stand in for them: the
//! display-path page of drift-rdp, the same page labelled as another project, and the step file
//! of drift-rdp's `SharedFrame` rework.

mod set_support;

use lesscode_core::dashboard::set::{self, ReportSet};
use lesscode_core::dashboard::text;
use serde_json::json;
use set_support::{Scratch, STEP_FILES};
use std::ffi::OsStr;
use std::fs;
use std::path::PathBuf;

const DISPLAY: &str = "Display path, 6 files";
const SHARED: &str = "SharedFrame, one type";
const OTHER: &str = "The same commits in another project";

/// The inputs in their order, and the notes: one about the set, one about each drift-rdp step.
fn inputs(s: &Scratch) -> Vec<PathBuf> {
    let notes = s.notes(
        &[
            ("a.html", "drift-rdp", DISPLAY),
            ("b.html", "toy-report", OTHER),
        ],
        json!({"notes": [
            {"about": "set", "text": "Three refactorings."},
            {"about": "1", "text": "Six files changed."},
            {"about": "3", "text": "One type of state."},
        ]}),
    );
    vec![
        s.input("a.html"),
        s.input("b.html"),
        s.input(STEP_FILES[0]),
        "--notes".into(),
        notes,
    ]
}

/// `step set` on the inputs with `more`, writing `name` and its page; the set as written.
fn width(s: &Scratch, name: &str, more: &[&str]) -> ReportSet {
    let out = s.out(&format!("{name}.json"));
    let mut args: Vec<&dyn AsRef<OsStr>> = Vec::new();
    let inputs = inputs(s);
    inputs.iter().for_each(|i| args.push(i));
    args.extend([&"--out" as &dyn AsRef<OsStr>, &out, &"--page"]);
    more.iter().for_each(|m| args.push(m));
    let (code, _, stderr) = s.set(&args);
    assert_eq!(code, Some(0), "{name}: {stderr}");
    let written = set::read(&fs::read_to_string(&out).unwrap()).unwrap();
    let page = fs::read_to_string(s.out(&format!("{name}.html"))).unwrap();
    assert_eq!(
        text::set_of(&page).unwrap(),
        written,
        "{name}: the page holds the set"
    );
    written
}

fn steps(set: &ReportSet) -> Vec<(&str, &str, Vec<&str>)> {
    set.steps
        .iter()
        .map(|s| {
            let notes = s.notes.iter().map(|n| n.text.as_str()).collect();
            (s.id.as_str(), s.title.as_str(), notes)
        })
        .collect()
}

#[test]
fn across_projects_one_project_and_one_refactoring_from_the_same_inputs() {
    let s = Scratch::new("widths");
    let across = width(&s, "across-projects", &[]);
    assert_eq!(
        steps(&across),
        [
            ("1", DISPLAY, vec!["Six files changed."]),
            ("2", OTHER, vec![]),
            ("3", SHARED, vec!["One type of state."]),
        ]
    );
    assert_eq!(across.notes.len(), 1);
    assert_eq!(across.projects.len(), 2);

    // One project: its refactorings numbered from 1, their notes with them, none of the set's.
    let project = width(&s, "project-drift-rdp", &["--only-project", "drift-rdp"]);
    assert_eq!(
        steps(&project),
        [
            ("1", DISPLAY, vec!["Six files changed."]),
            ("2", SHARED, vec!["One type of state."]),
        ]
    );
    assert!(project.notes.is_empty());
    let names: Vec<_> = project.projects.iter().map(|p| p.name.as_deref()).collect();
    assert_eq!(names, [Some("drift-rdp")]);

    // One refactoring, named by its place among the inputs.
    let one = width(&s, "run-shared-frame", &["--only-step", "3"]);
    assert_eq!(steps(&one), [("1", SHARED, vec!["One type of state."])]);
    assert!(one.notes.is_empty());
    let both = width(
        &s,
        "both",
        &["--only-project", "drift-rdp", "--only-step", "1"],
    );
    assert_eq!(steps(&both), [("1", DISPLAY, vec!["Six files changed."])]);

    // The same inputs and the same narrowing give the same bytes.
    let before = s.files("out");
    width(
        &s,
        "project-drift-rdp",
        &["--only-project", "drift-rdp", "--force"],
    );
    assert_eq!(s.files("out"), before);
}

#[test]
fn a_project_shown_by_counts_only_that_the_narrowing_left_out_is_no_refusal() {
    let s = Scratch::new("narrow-counts");
    let set = width(
        &s,
        "project",
        &[
            "--only-project",
            "drift-rdp",
            "--without-names-of",
            "toy-report",
        ],
    );
    assert_eq!(set.steps.len(), 2);
    assert!(set.projects.iter().all(|p| !p.counts_only));
}

#[test]
fn a_project_or_a_place_that_names_nothing_ends_with_3_and_writes_nothing() {
    let s = Scratch::new("narrow-nothing");
    for (more, names) in [
        (
            vec!["--only-project", "drift"],
            "--only-project: no input is about the project drift",
        ),
        (
            vec!["--only-step", "4"],
            "--only-step: there is no refactoring at place 4",
        ),
        (vec!["--only-step", "0"], "--only-step"),
        (
            vec!["--only-project", "toy-report", "--only-step", "1"],
            "no refactoring satisfies both",
        ),
    ] {
        let out = s.out("set.json");
        let inputs = inputs(&s);
        let mut args: Vec<&dyn AsRef<OsStr>> = inputs.iter().map(|i| i as _).collect();
        args.extend([&"--out" as &dyn AsRef<OsStr>, &out, &"--page"]);
        more.iter().for_each(|m| args.push(m));
        let (code, stdout, stderr) = s.set(&args);
        assert_eq!(code, Some(3), "{more:?}: {stdout}{stderr}");
        assert!(stderr.contains(names), "{more:?}: {stderr}");
        assert_eq!(s.names_in("out"), Vec::<String>::new());
    }
}
