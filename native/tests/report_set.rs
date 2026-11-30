//! `step set` through the binary (`.kiro/specs/report-set`, task 6.2): every input is read and
//! checked before anything is written; the set first, then the page where it is asked for.

mod set_support;

use lesscode_core::dashboard::set;
use lesscode_core::dashboard::text;
use serde_json::json;
use set_support::{Scratch, STEP_FILES};
use std::fs;

const A: (&str, &str, &str) = ("a.html", "drift-rdp", "Display path, 6 files");
const B: (&str, &str, &str) = (
    "b.html",
    "toy-report",
    "The same commits in another project",
);

#[test]
fn three_steps_from_two_pages_and_a_step_file_with_the_page() {
    let s = Scratch::new("three");
    let notes = s.notes(
        &[A, B],
        json!({"notes": [{"about": "set", "text": "Three of them."}]}),
    );
    let inputs = s.files("inputs");
    let (a, b, step) = (s.input("a.html"), s.input("b.html"), s.input(STEP_FILES[0]));
    let out = s.out("set.json");
    let (code, stdout, stderr) =
        s.set(&[&a, &b, &step, &"--notes", &notes, &"--out", &out, &"--page"]);
    assert_eq!(code, Some(0), "{stderr}");
    let page_place = s.out("set.html");
    assert_eq!(
        stdout,
        format!(
            "The set is at {}\nThe page is at {}\n",
            out.display(),
            page_place.display()
        )
    );

    let written = set::read(&fs::read_to_string(&out).unwrap()).unwrap();
    let titles: Vec<&str> = written.steps.iter().map(|s| s.title.as_str()).collect();
    assert_eq!(
        titles,
        [A.2, B.2, "SharedFrame, one type"],
        "in the order of the inputs"
    );
    let projects: Vec<Option<&str>> = written.projects.iter().map(|p| p.name.as_deref()).collect();
    assert_eq!(projects, [Some("drift-rdp"), Some("toy-report")]);
    assert_eq!(written.notes.len(), 1);
    assert!(
        !written.steps[2].judged,
        "a step file is stated, not judged here"
    );

    let page = fs::read_to_string(&page_place).unwrap();
    assert_eq!(text::set_of(&page).unwrap(), written);
    // Nothing of the inputs changed, nothing was written beside them, and only the two files out.
    assert_eq!(s.files("inputs"), inputs);
    assert_eq!(s.names_in("out"), ["set.html", "set.json"]);

    // The same inputs give the same set and the same page.
    let (code, _, stderr) = s.set(&[
        &a, &b, &step, &"--notes", &notes, &"--out", &out, &"--page", &"--force",
    ]);
    assert_eq!(code, Some(0), "{stderr}");
    let again = s.files("out");
    assert_eq!(again["set.json"], fs::read(&out).unwrap());
    assert_eq!(String::from_utf8(again["set.html"].clone()).unwrap(), page);
}

#[test]
fn a_set_of_one_and_no_page_without_the_wish() {
    let s = Scratch::new("one");
    let notes = s.notes(&[A], json!({}));
    let out = s.out("one.json");
    let (code, stdout, stderr) = s.set(&[&s.input("a.html"), &"--notes", &notes, &"--out", &out]);
    assert_eq!(code, Some(0), "{stderr}");
    assert_eq!(stdout, format!("The set is at {}\n", out.display()));
    let written = set::read(&fs::read_to_string(&out).unwrap()).unwrap();
    assert_eq!(written.steps.len(), 1);
    assert_eq!(s.names_in("out"), ["one.json"]);
}

#[test]
fn a_page_at_a_place_of_its_own() {
    let s = Scratch::new("place");
    let out = s.out("set.json");
    let page = s.out("shown.html");
    let step = s.input(STEP_FILES[0]);
    let (code, _, stderr) = s.set(&[&step, &"--page", &page, &"--out", &out]);
    assert_eq!(code, Some(0), "{stderr}");
    assert_eq!(s.names_in("out"), ["set.json", "shown.html"]);
}

/// Each refusal ends with 3, names the file, and writes nothing.
fn refused(s: &Scratch, args: &[&dyn AsRef<std::ffi::OsStr>], names: &str) {
    let before = s.files("out");
    let (code, stdout, stderr) = s.set(args);
    assert_eq!(code, Some(3), "{stdout}{stderr}");
    assert!(stderr.contains(names), "{names} is not in: {stderr}");
    assert_eq!(stdout, "");
    assert_eq!(s.files("out"), before);
}

#[test]
fn an_unfinished_run_is_refused_and_nothing_is_written() {
    let s = Scratch::new("unfinished");
    let page = fs::read_to_string(s.input("a.html")).unwrap();
    let mut run = text::data_of(&page).unwrap();
    run["ended"] = json!(false);
    s.write_input("a.html", &text::with_data(&page, &run).unwrap());
    let notes = s.notes(&[A], json!({}));
    let step = s.input(STEP_FILES[0]);
    let out = s.out("set.json");
    let args: [&dyn AsRef<std::ffi::OsStr>; 7] = [
        &step,
        &s.input("a.html"),
        &"--notes",
        &notes,
        &"--out",
        &out,
        &"--page",
    ];
    refused(&s, &args, "a.html");
}

#[test]
fn two_contradicting_inputs_are_refused_and_nothing_is_written() {
    let s = Scratch::new("contradict");
    let again = json!({"schema": 1, "kind": "lesscode step", "project": "drift-rdp",
        "title": "Display path again",
        "before": "949127d9dfa1663e5cff8acbf92052e17a24cd7a",
        "after": "ba2963bc5338f26b113af3cc104491cc467b4115", "outcome": "Rejected"});
    s.write_input("again.json", &again.to_string());
    let notes = s.notes(&[A], json!({}));
    let out = s.out("set.json");
    let args: [&dyn AsRef<std::ffi::OsStr>; 6] = [
        &s.input("a.html"),
        &s.input("again.json"),
        &"--notes",
        &notes,
        &"--out",
        &out,
    ];
    refused(&s, &args, "a.html and again.json");
}

#[test]
fn a_file_in_the_way_is_refused_without_force_and_nothing_is_written() {
    let s = Scratch::new("in-the-way");
    let step = s.input(STEP_FILES[0]);
    let out = s.out("set.json");
    fs::write(&out, "kept").unwrap();
    refused(&s, &[&step, &"--out", &out, &"--page"], "set.json");
    // The page in the way, the set not: neither is written.
    fs::remove_file(&out).unwrap();
    fs::write(s.out("set.html"), "kept").unwrap();
    refused(&s, &[&step, &"--out", &out, &"--page"], "set.html");
    // An input is never written over, not even with --force.
    refused(&s, &[&step, &"--out", &step, &"--force"], STEP_FILES[0]);
    // One place for the set and the page.
    refused(
        &s,
        &[&step, &"--out", &out, &"--page", &out, &"--force"],
        "one file",
    );

    let (code, _, stderr) = s.set(&[&step, &"--out", &out, &"--page", &"--force"]);
    assert_eq!(code, Some(0), "{stderr}");
    assert_ne!(fs::read(s.out("set.html")).unwrap(), b"kept");
}

#[test]
fn an_input_that_is_not_there_is_refused_by_its_place() {
    let s = Scratch::new("missing");
    let out = s.out("set.json");
    refused(&s, &[&s.input("gone.html"), &"--out", &out], "gone.html");
}
