//! `step set` through the binary (`.kiro/specs/report-set`, task 6.2): every input is read and
//! checked before anything is written; the set first, then the page where it is asked for.

use lesscode_core::dashboard::set;
use lesscode_core::dashboard::text;
use serde_json::{json, Value};
use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;

const FIXTURES: &str = concat!(env!("CARGO_MANIFEST_DIR"), "/tests/fixtures/report_set");
/// The step file of the fixtures and the two receipts it names beside it.
const STEP_FILES: [&str; 3] = ["step-shared-frame.json", "sf-before.json", "sf-after.json"];

/// A new directory of its own for one test, with the inputs in `inputs` and nothing in `out`.
struct Scratch {
    root: PathBuf,
}

impl Scratch {
    fn new(name: &str) -> Scratch {
        let root = std::env::temp_dir().join(format!("lc-set-{name}-{}", std::process::id()));
        let _ = fs::remove_dir_all(&root);
        fs::create_dir_all(root.join("inputs")).unwrap();
        fs::create_dir_all(root.join("out")).unwrap();
        for file in STEP_FILES {
            fs::copy(
                Path::new(FIXTURES).join(file),
                root.join("inputs").join(file),
            )
            .unwrap();
        }
        let check = fs::read(Path::new(FIXTURES).join("check.html")).unwrap();
        for page in ["a.html", "b.html"] {
            fs::write(root.join("inputs").join(page), &check).unwrap();
        }
        Scratch { root }
    }

    fn input(&self, name: &str) -> PathBuf {
        self.root.join("inputs").join(name)
    }

    fn out(&self, name: &str) -> PathBuf {
        self.root.join("out").join(name)
    }

    fn write_input(&self, name: &str, text: &str) {
        fs::write(self.input(name), text).unwrap();
    }

    /// The notes file, with a label for each named page.
    fn notes(&self, pages: &[(&str, &str, &str)], more: Value) -> PathBuf {
        let labels: Vec<Value> = pages
            .iter()
            .map(|(about, project, title)| json!({"about": about, "project": project, "title": title}))
            .collect();
        let mut file = json!({"schema": 1, "kind": "lesscode notes", "labels": labels});
        file.as_object_mut()
            .unwrap()
            .extend(more.as_object().unwrap().clone());
        self.write_input("notes.json", &file.to_string());
        self.input("notes.json")
    }

    /// Every file of a directory with its bytes.
    fn files(&self, dir: &str) -> BTreeMap<String, Vec<u8>> {
        fs::read_dir(self.root.join(dir))
            .unwrap()
            .map(|e| e.unwrap())
            .map(|e| {
                (
                    e.file_name().to_string_lossy().into_owned(),
                    fs::read(e.path()).unwrap(),
                )
            })
            .collect()
    }

    fn names_in(&self, dir: &str) -> Vec<String> {
        self.files(dir).into_keys().collect()
    }

    /// `step set` with `args`, from the scratch directory: exit code, standard output and error.
    fn set(&self, args: &[&dyn AsRef<std::ffi::OsStr>]) -> (Option<i32>, String, String) {
        let output = Command::new(env!("CARGO_BIN_EXE_lesscode-core"))
            .arg("step")
            .arg("set")
            .args(args.iter().map(|a| a.as_ref()))
            .current_dir(&self.root)
            .output()
            .unwrap();
        let text = |bytes: Vec<u8>| String::from_utf8(bytes).unwrap();
        (
            output.status.code(),
            text(output.stdout),
            text(output.stderr),
        )
    }
}

impl Drop for Scratch {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.root);
    }
}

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
