//! `step set --without-names-of` through the binary (`.kiro/specs/report-set`, task 6.3): the
//! names of a project shown by counts only are out of the set and the page, counts and calls are
//! kept, and the last search refuses a distinctive name and warns of an everyday word. The fixture
//! project has a function named `run`.

mod set_support;

use lesscode_core::dashboard::set::{self, ReportSet};
use lesscode_core::dashboard::set_names::{names_in, without_names};
use lesscode_core::dashboard::text;
use serde_json::{json, Value};
use set_support::Scratch;
use std::fs;
use std::path::PathBuf;

const PROJECT: &str = "drift-rdp";
const LABEL: (&str, &str, &str) = ("check.html", PROJECT, "Display path, 6 files");
const PAGE: &str = include_str!("../page/run.html");
const LIBRARY: &str = include_str!("../page/htm-preact-standalone.umd.js");

/// Whether `name` stands in `text` as a word of its own, as the last search reads it.
fn stands_in(text: &str, name: &str) -> bool {
    let word = |c: Option<char>| c.is_some_and(|c| c.is_alphanumeric() || c == '_');
    text.match_indices(name).any(|(at, _)| {
        !word(text[..at].chars().next_back()) && !word(text[at + name.len()..].chars().next())
    })
}

/// The scratch directory with the fixture page as `check.html` and the notes file with `notes`.
fn scratch(name: &str, notes: Value) -> (Scratch, PathBuf, PathBuf) {
    let s = Scratch::new(name);
    let page = fs::read(s.input("a.html")).unwrap();
    fs::write(s.input("check.html"), page).unwrap();
    let notes = s.notes(&[LABEL], json!({ "notes": notes }));
    let check = s.input("check.html");
    (s, check, notes)
}

fn read(place: &PathBuf) -> ReportSet {
    set::read(&fs::read_to_string(place).unwrap()).unwrap()
}

/// Every string of `value` made empty: what stays are the counts and the shape of the calls.
fn shape(value: &Value) -> Value {
    match value {
        Value::String(_) => json!(""),
        Value::Array(items) => items.iter().map(shape).collect(),
        Value::Object(map) => map.iter().map(|(k, v)| (k.clone(), shape(v))).collect(),
        other => other.clone(),
    }
}

#[test]
fn no_name_of_the_project_is_in_the_set_or_the_page_and_the_counts_are_kept() {
    let (s, check, notes) = scratch("counts-only", json!([]));
    let plain_out = s.out("plain.json");
    let (code, _, stderr) = s.set(&[&check, &"--notes", &notes, &"--out", &plain_out]);
    assert_eq!(code, Some(0), "{stderr}");
    let out = s.out("set.json");
    let args: [&dyn AsRef<std::ffi::OsStr>; 8] = [
        &check,
        &"--notes",
        &notes,
        &"--out",
        &out,
        &"--page",
        &"--without-names-of",
        &PROJECT,
    ];
    let (code, stdout, stderr) = s.set(&args);
    assert_eq!(code, Some(0), "{stderr}");
    assert_eq!(stdout.lines().count(), 2, "{stdout}");

    let plain = read(&plain_out);
    let counted = read(&out);
    let mut expected = plain.clone();
    let names = without_names(&mut expected, PROJECT).unwrap();
    assert!(
        names.iter().any(|n| n == "run"),
        "the fixture has a function named run"
    );
    assert_eq!(
        counted, expected,
        "the command leaves out what the removal of names does"
    );

    // No distinctive name stands in the set or the page; the everyday ones are the warnings.
    let set_text = fs::read_to_string(&out).unwrap();
    let page = fs::read_to_string(s.out("set.html")).unwrap();
    assert_eq!(text::set_of(&page).unwrap(), counted);
    // The view library is the same text in every page; `event` is a word of its code.
    assert!(page.contains(LIBRARY), "the library is not in the page");
    let page = page.replacen(LIBRARY, "", 1);
    let distinctive: Vec<&String> = names.iter().filter(|n| !stands_in(PAGE, n)).collect();
    assert!(!distinctive.is_empty());
    for name in &distinctive {
        assert!(!stands_in(&set_text, name), "{name} is in the set");
        assert!(!stands_in(&page, name), "{name} is in the page");
    }
    let warned = names_in(&counted, "p1", &names, PAGE);
    assert!(warned.iter().all(|f| f.everyday));
    let warnings: Vec<&str> = stderr
        .lines()
        .filter(|l| l.starts_with("warning: "))
        .collect();
    assert_eq!(warnings.len(), warned.len(), "{stderr}");
    for (line, found) in warnings.iter().zip(&warned) {
        assert!(
            line.contains(&format!("{}: \"{}\"", found.place, found.word)),
            "{line}"
        );
    }

    // The repository and the branch are withheld; counts and calls are as before.
    let (before, after) = (&plain.steps[0], &counted.steps[0]);
    let repository = before
        .code
        .repository
        .clone()
        .expect("the page names its repository");
    assert!(!set_text.contains(&repository) && !page.contains(&repository));
    assert_eq!(
        (after.code.repository.as_deref(), after.code.withheld),
        (None, true)
    );
    assert_eq!(counted.projects[0].name, None);
    assert!(counted.projects[0].counts_only);
    let numbers = |s: &set::Step| -> Vec<_> {
        s.metrics
            .iter()
            .map(|r| (r.dimension.clone(), r.before.clone(), r.after.clone()))
            .collect()
    };
    assert_eq!(numbers(after), numbers(before));
    for part in ["/report/graph", "/faults", "/report/functions"] {
        let of = |s: &set::Step| shape(s.run.pointer(part).unwrap_or(&Value::Null));
        assert_eq!(of(after), of(before), "{part}");
    }
}

#[test]
fn a_note_with_a_distinctive_name_ends_with_3_and_names_the_word() {
    let note = json!([{"about": "set", "text": "try_gpu falls back once on this machine."}]);
    let (s, check, notes) = scratch("distinctive", note);
    let out = s.out("set.json");
    let args: [&dyn AsRef<std::ffi::OsStr>; 8] = [
        &check,
        &"--notes",
        &notes,
        &"--out",
        &out,
        &"--page",
        &"--without-names-of",
        &PROJECT,
    ];
    let (code, stdout, stderr) = s.set(&args);
    assert_eq!(code, Some(3), "{stdout}{stderr}");
    assert!(
        stderr.contains("notes[0]") && stderr.contains("\"try_gpu\""),
        "{stderr}"
    );
    assert_eq!(stdout, "");
    assert_eq!(s.names_in("out"), Vec::<String>::new());
}

#[test]
fn a_note_with_an_everyday_word_is_written_with_a_warning() {
    let text = "The first run of the tests took longer.";
    let (s, check, notes) = scratch("everyday", json!([{"about": "set", "text": text}]));
    let out = s.out("set.json");
    let args: [&dyn AsRef<std::ffi::OsStr>; 7] = [
        &check,
        &"--notes",
        &notes,
        &"--out",
        &out,
        &"--without-names-of",
        &PROJECT,
    ];
    let (code, stdout, stderr) = s.set(&args);
    assert_eq!(code, Some(0), "{stderr}");
    assert_eq!(stdout, format!("The set is at {}\n", out.display()));
    assert!(stderr.contains("warning: notes[0]: \"run\""), "{stderr}");
    assert_eq!(read(&out).notes[0].text, text);
}

#[test]
fn a_project_that_is_not_among_the_inputs_ends_with_3() {
    let (s, check, notes) = scratch("unknown", json!([]));
    let out = s.out("set.json");
    let args: [&dyn AsRef<std::ffi::OsStr>; 7] = [
        &check,
        &"--notes",
        &notes,
        &"--out",
        &out,
        &"--without-names-of",
        &"drift",
    ];
    let (code, _, stderr) = s.set(&args);
    assert_eq!(code, Some(3));
    assert!(
        stderr.contains("projects: no refactoring of the inputs is of the project drift"),
        "{stderr}"
    );
    assert_eq!(s.names_in("out"), Vec::<String>::new());
}
