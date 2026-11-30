//! The inputs of a set: report pages, step files and the notes file, each turned into what
//! `dashboard::set_build::build` takes.
//!
//! Governed by `.kiro/specs/report-set/design.md` (`set_inputs`, as amended 2026-11-27) and the
//! tasks of group 4. Nothing here reads a file: the command hands over each input's name and bytes,
//! in the order they were named, and the bytes of a file that a step file names, such as a receipt,
//! through `beside`. A file is a report page when a run can be taken out of it, in any
//! version of the page; a step file or the notes file when its `kind` says so. A report page names
//! neither its project nor the refactoring, so both come from a label in the notes file, found by
//! the page's file name (D4). Every refusal names the file.

use std::collections::BTreeMap;

use serde::Deserialize;
use serde_json::Value;

use super::set_stated::stated;
use crate::dashboard::set::{Code, Custom, Input, InputKind, Refused};
use crate::dashboard::set_build::{Entry, Notes, PlacedNote};
use crate::dashboard::set_map::map_row;
use crate::dashboard::{snapshot, text, vocabulary};
use crate::receipt::sha256_hex;

/// What a notes file says it is.
pub const NOTES_KIND: &str = "lesscode notes";
/// What a step file says it is.
pub const STEP_KIND: &str = "lesscode step";
/// The version of the notes file's format.
pub const NOTES_FORMAT: u32 = 1;

/// Gives the bytes of a file an input names, by the input and the place it gives.
pub type Beside = dyn Fn(&Named, &str) -> Result<Vec<u8>, String>;

/// One input as it was named: its file name, which labels and the set use, and its bytes.
#[derive(Debug, Clone)]
pub struct Named {
    pub name: String,
    pub bytes: Vec<u8>,
}

#[derive(Debug, Default, Deserialize)]
#[serde(deny_unknown_fields)]
struct NotesFile {
    schema: u32,
    /// Told by `kind_of` before the file is read as notes.
    #[serde(rename = "kind")]
    _kind: String,
    #[serde(default)]
    author: Option<String>,
    #[serde(default)]
    notes: Vec<NoteOf>,
    #[serde(default)]
    labels: Vec<Label>,
    /// Definitions of the wordings of a run's rows that name no term.
    #[serde(default)]
    custom: Vec<Custom>,
}

/// A note about the set (`"set"`) or about the refactoring at a place among the inputs.
#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
struct NoteOf {
    about: String,
    text: String,
    #[serde(default)]
    by: Option<String>,
}

/// The project and the title of the refactoring of one report page.
#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
struct Label {
    /// The page's file name.
    about: String,
    project: String,
    title: String,
}

/// One input, told apart by what it holds.
enum File {
    Page(Value),
    Stated(Value),
    Notes(NotesFile),
}

fn refuse<T>(part: impl Into<String>, why: impl Into<String>) -> Result<T, Refused> {
    Err(Refused::Part {
        part: part.into(),
        why: why.into(),
    })
}

const NEITHER: &str =
    "it is neither a report page lesscode wrote, nor a step file, nor a notes file";

/// What one input is.
fn kind_of(input: &Named) -> Result<File, Refused> {
    let name = &input.name;
    let Ok(text) = std::str::from_utf8(&input.bytes) else {
        return refuse(name, format!("{NEITHER}: it is not text"));
    };
    let Ok(value) = serde_json::from_str::<Value>(text) else {
        let run = text::data_of(text).or_else(|why| refuse(name, format!("{NEITHER}: {why}")))?;
        return Ok(File::Page(run));
    };
    let kind = value.get("kind").and_then(Value::as_str).map(str::to_owned);
    match kind.as_deref() {
        Some(NOTES_KIND) => {
            let notes = NotesFile::deserialize(&value).or_else(|e| refuse(name, e.to_string()))?;
            if notes.schema != NOTES_FORMAT {
                let why = format!("{} is not a format version of the notes file", notes.schema);
                return refuse(format!("{name}: schema"), why);
            }
            Ok(File::Notes(notes))
        }
        Some(STEP_KIND) => Ok(File::Stated(value)),
        _ => refuse(
            name,
            format!("{NEITHER}: its kind is neither {NOTES_KIND:?} nor {STEP_KIND:?}"),
        ),
    }
}

/// The labels by the page they name. A label names a report page among the inputs, and a page
/// has at most one.
fn labels<'a>(
    files: &[(&Named, File)],
    notes: &'a NotesFile,
    at: &str,
) -> Result<BTreeMap<&'a str, &'a Label>, Refused> {
    let mut by_page = BTreeMap::new();
    for (k, label) in notes.labels.iter().enumerate() {
        let at = format!("{at}: labels[{k}]");
        let about = &label.about;
        match files.iter().find(|(input, _)| &input.name == about) {
            Some((_, File::Page(_))) => {}
            Some((_, File::Stated(_))) => {
                let why = format!("{about:?} is a step file, which states its own project and title; a label is for a report page");
                return refuse(at, why);
            }
            Some((_, File::Notes(_))) => return refuse(at, format!("{about:?} is the notes file")),
            None => {
                return refuse(
                    at,
                    format!("it is about {about:?}, which is not among the inputs"),
                )
            }
        }
        if by_page.insert(about.as_str(), label).is_some() {
            return refuse(at, format!("{about:?} has a label already"));
        }
    }
    Ok(by_page)
}

/// The code a run was about, from its subject.
fn code(run: &Value) -> Code {
    let subject = &run["subject"];
    let word = |key: &str| subject.get(key).and_then(Value::as_str).map(str::to_owned);
    Code {
        repository: word("repository"),
        branch: word("branch"),
        before: word("compared_with"),
        after: word("commit"),
        uncommitted: subject.get("dirty").and_then(Value::as_bool),
        withheld: false,
    }
}

/// The refactoring of a report page.
fn page(
    input: &Named,
    run: Value,
    label: Option<&Label>,
    defined: &[Custom],
) -> Result<Entry, Refused> {
    let name = &input.name;
    let format = run["schema"].as_u64() == Some(u64::from(snapshot::SCHEMA));
    if !format || !run["command"].is_string() {
        return refuse(
            name,
            format!("the page holds no run of format {}", snapshot::SCHEMA),
        );
    }
    if run["ended"] != Value::Bool(true) {
        return refuse(name, "the run of this page did not end");
    }
    let Some(label) = label else {
        let why = "the page has no label: a report page names neither its project nor the refactoring, and the notes file names both under labels, by the page's file name";
        return refuse(name, why);
    };
    let v = vocabulary::bundled().or_else(|e| refuse("vocabulary", e.to_string()))?;
    let lenses = run.pointer("/report/lenses").and_then(Value::as_array);
    let mut metrics = Vec::new();
    for (k, lens) in lenses.into_iter().flatten().enumerate() {
        metrics.extend(map_row(
            v,
            lens,
            &format!("{name}: report.lenses[{k}]"),
            defined,
        )?);
    }
    Ok(Entry {
        input: Input {
            name: name.clone(),
            sha256: sha256_hex(&input.bytes),
            kind: InputKind::Report,
            ended: run["heartbeat"].as_str().map(str::to_owned),
        },
        project: label.project.clone(),
        title: label.title.clone(),
        judged: true,
        outcome_from: None,
        code: code(&run),
        metrics,
        model: None,
        run,
    })
}

/// The notes file as `build` takes it.
fn notes_of(input: &Named, file: &NotesFile) -> Notes {
    let placed = file.notes.iter().map(|n| PlacedNote {
        about: n.about.clone(),
        text: n.text.clone(),
        by: n.by.clone(),
    });
    Notes {
        input: Input {
            name: input.name.clone(),
            sha256: sha256_hex(&input.bytes),
            kind: InputKind::Notes,
            ended: None,
        },
        author: file.author.clone(),
        notes: placed.collect(),
    }
}

/// The notes file among the inputs, if there is one; a set takes one at most.
fn the_notes<'a>(
    files: &'a [(&Named, File)],
) -> Result<Option<(&'a Named, &'a NotesFile)>, Refused> {
    let mut all = files.iter().filter_map(|(input, file)| match file {
        File::Notes(notes) => Some((*input, notes)),
        _ => None,
    });
    let first = all.next();
    match all.next() {
        Some((second, _)) => refuse(
            &second.name,
            "a set takes one notes file, and another was named before it",
        ),
        None => Ok(first),
    }
}

/// Two inputs about one project at the same commits must not differ in their outcome. Inputs
/// that name no commit say nothing about which refactoring they are, and are not compared.
fn contradictions(entries: &[Entry]) -> Result<(), Refused> {
    let commits = |e: &Entry| (e.code.before.clone(), e.code.after.clone());
    for (k, later) in entries.iter().enumerate() {
        let known = commits(later) != (None, None);
        let same = |e: &&Entry| e.project == later.project && commits(e) == commits(later);
        let Some(earlier) = entries[..k].iter().filter(same).find(|_| known) else {
            continue;
        };
        let (a, b) = (&earlier.run["outcome"], &later.run["outcome"]);
        if a != b {
            let (before, after) = commits(later);
            let at = |c: Option<String>| c.unwrap_or_else(|| "none".to_owned());
            let why = format!(
                "both are about {} from commit {} to {}, and their outcomes differ: {a} in {}, {b} in {}",
                later.project, at(before), at(after), earlier.input.name, later.input.name
            );
            return refuse(
                format!("{} and {}", earlier.input.name, later.input.name),
                why,
            );
        }
    }
    Ok(())
}

/// The refactorings of the inputs, in the order they were named, and the notes file if one is
/// among them. `beside` gives the bytes of a file an input names, by the place the input gives.
pub fn read(inputs: &[Named], beside: &Beside) -> Result<(Vec<Entry>, Option<Notes>), Refused> {
    for (k, input) in inputs.iter().enumerate() {
        if inputs[..k].iter().any(|earlier| earlier.name == input.name) {
            return refuse(
                &input.name,
                "two inputs have this file name, and labels and the set name an input by it",
            );
        }
    }
    let files: Vec<(&Named, File)> = inputs
        .iter()
        .map(|i| Ok((i, kind_of(i)?)))
        .collect::<Result<_, Refused>>()?;
    let notes = the_notes(&files)?;
    let none = NotesFile::default();
    let (at, file) = notes.map_or(("", &none), |(input, file)| (input.name.as_str(), file));
    let labels = labels(&files, file, at)?;
    let mut entries = Vec::new();
    for (input, kind) in &files {
        match kind {
            File::Page(run) => {
                let label = labels.get(input.name.as_str()).copied();
                entries.push(page(input, run.clone(), label, &file.custom)?);
            }
            File::Stated(value) => {
                let beside = |place: &str| beside(input, place);
                entries.push(stated(&input.name, &input.bytes, value, &beside)?);
            }
            File::Notes(_) => {}
        }
    }
    contradictions(&entries)?;
    Ok((entries, notes.map(|(input, file)| notes_of(input, file))))
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::dashboard::set::{read as read_set, MetricRow};
    use crate::dashboard::set_build::{build, Narrow};
    use serde_json::json;

    /// A page lesscode 2.1.0 wrote for a step of the renderer rework; the set `page/set-run.json`
    /// was made from it by the prototype the owner accepted (R202).
    const CHECK: &[u8] = include_bytes!("../../tests/fixtures/report_set/check.html");
    const SET_RUN: &str = include_str!("../../page/set-run.json");

    fn named(name: &str, bytes: impl Into<Vec<u8>>) -> Named {
        Named {
            name: name.to_owned(),
            bytes: bytes.into(),
        }
    }

    fn notes(value: Value) -> Named {
        let mut file = json!({"schema": 1, "kind": NOTES_KIND});
        file.as_object_mut()
            .unwrap()
            .extend(value.as_object().unwrap().clone());
        named("notes.json", file.to_string())
    }

    fn label(about: &str) -> Value {
        json!({"about": about, "project": "drift-rdp", "title": "Display path, 6 files"})
    }

    /// The fixture page with its run changed by `change`.
    fn changed(change: impl FnOnce(&mut Value)) -> Vec<u8> {
        let page = std::str::from_utf8(CHECK).unwrap();
        let mut run = text::data_of(page).unwrap();
        change(&mut run);
        text::with_data(page, &run).unwrap().into_bytes()
    }

    /// The inputs, with no file beside them.
    fn read(inputs: &[Named]) -> Result<(Vec<Entry>, Option<Notes>), Refused> {
        super::read(inputs, &|_, place| Err(format!("no file {place}")))
    }

    fn refused(inputs: &[Named]) -> String {
        read(inputs).unwrap_err().to_string()
    }

    #[test]
    fn a_page_with_its_label_is_the_step_the_prototype_made() {
        let inputs = [
            named("check.html", CHECK),
            notes(json!({"labels": [label("check.html")]})),
        ];
        let (entries, notes) = read(&inputs).unwrap();
        let expected = read_set(SET_RUN).unwrap();
        assert_eq!(entries.len(), 1);
        assert_eq!(entries[0].input, expected.inputs[1]);
        assert_eq!(
            (entries[0].project.as_str(), entries[0].title.as_str()),
            ("drift-rdp", "Display path, 6 files")
        );
        let set = build(entries, notes, &Narrow::default(), expected.tool.clone()).unwrap();
        let (step, want) = (&set.steps[0], &expected.steps[0]);
        assert_eq!(step.title, want.title);
        assert_eq!((step.judged, &step.outcome_from), (true, &None));
        assert_eq!(step.code, want.code);
        assert_eq!(step.metrics, want.metrics);
        assert_eq!(step.run, want.run);
        assert_eq!(
            step.run["report"]["functions"],
            want.run["report"]["functions"]
        );
        assert_eq!(set.as_of.as_deref(), Some("2026-11-26T13:48:39.489Z"));
    }

    #[test]
    fn the_code_is_the_runs_subject() {
        let (entries, _) = read(&[
            named("check.html", CHECK),
            notes(json!({"labels": [label("check.html")]})),
        ])
        .unwrap();
        let code = &entries[0].code;
        assert_eq!(
            code.repository.as_deref(),
            Some("D:/BuildArtifacts/drift-rdp/lesscode-renderer-rework")
        );
        assert_eq!(code.branch.as_deref(), Some("lesscode/renderer-rework"));
        assert_eq!(
            code.before.as_deref(),
            Some("949127d9dfa1663e5cff8acbf92052e17a24cd7a")
        );
        assert_eq!(
            code.after.as_deref(),
            Some("ba2963bc5338f26b113af3cc104491cc467b4115")
        );
        assert_eq!((code.uncommitted, code.withheld), (Some(false), false));
    }

    #[test]
    fn a_page_of_a_run_without_a_report_has_no_rows() {
        let plan = changed(|run| {
            run["command"] = json!("step plan");
            run["report"] = Value::Null;
        });
        let (entries, _) = read(&[
            named("plan.html", plan),
            notes(json!({"labels": [label("plan.html")]})),
        ])
        .unwrap();
        assert_eq!(entries[0].metrics, Vec::<MetricRow>::new());
    }

    #[test]
    fn a_handed_in_row_without_a_term_needs_its_definition() {
        let handed = json!({"lens": "State", "measure": "ways T can be written", "before": 16, "after": 6,
            "expected": "falls", "moved": true, "measured": true, "command": "counted by hand", "handed_in": true});
        let page = changed(|run| run["report"]["lenses"][5] = handed.clone());
        let labelled = json!({"labels": [label("check.html")]});
        let why = refused(&[named("check.html", page.clone()), notes(labelled)]);
        assert!(
            why.starts_with(
                "check.html: report.lenses[5], lens \"State\": \"ways T can be written\": "
            ),
            "{why}"
        );
        let defined = json!({"labels": [label("check.html")],
            "custom": [{"label": "ways T can be written", "definition": "The ways a value of T can be written."}]});
        let (entries, _) = read(&[named("check.html", page), notes(defined)]).unwrap();
        let row = entries[0]
            .metrics
            .iter()
            .find(|r| r.custom.is_some())
            .unwrap();
        assert_eq!(
            (row.dimension.as_str(), row.evidence.as_deref()),
            ("mutable-state", Some("reported"))
        );
        assert_eq!(
            row.custom.as_ref().unwrap().definition,
            "The ways a value of T can be written."
        );
    }

    #[test]
    fn a_lens_that_names_no_dimension_is_refused_with_the_file() {
        let page = changed(|run| run["report"]["lenses"][0]["lens"] = json!("Happiness"));
        let why = refused(&[
            named("check.html", page),
            notes(json!({"labels": [label("check.html")]})),
        ]);
        assert_eq!(why, "check.html: report.lenses[0], lens \"Happiness\": the vocabulary has no dimension of this name");
    }

    #[test]
    fn a_page_whose_run_did_not_end_is_refused() {
        let page = changed(|run| run["ended"] = json!(false));
        let why = refused(&[
            named("check.html", page),
            notes(json!({"labels": [label("check.html")]})),
        ]);
        assert_eq!(why, "check.html: the run of this page did not end");
    }

    #[test]
    fn a_page_without_a_label_is_refused() {
        let why = refused(&[named("check.html", CHECK)]);
        assert!(
            why.starts_with("check.html: the page has no label"),
            "{why}"
        );
        let why = refused(&[named("check.html", CHECK), notes(json!({"labels": []}))]);
        assert!(
            why.starts_with("check.html: the page has no label"),
            "{why}"
        );
    }

    #[test]
    fn a_label_for_a_file_that_is_not_an_input_is_refused() {
        let why = refused(&[
            named("check.html", CHECK),
            notes(json!({"labels": [label("check.html"), label("other.html")]})),
        ]);
        assert_eq!(
            why,
            "notes.json: labels[1]: it is about \"other.html\", which is not among the inputs"
        );
    }

    #[test]
    fn two_labels_for_one_file_are_refused() {
        let why = refused(&[
            named("check.html", CHECK),
            notes(json!({"labels": [label("check.html"), label("check.html")]})),
        ]);
        assert_eq!(
            why,
            "notes.json: labels[1]: \"check.html\" has a label already"
        );
    }

    #[test]
    fn a_label_for_a_step_file_is_refused() {
        let step = named(
            "step.json",
            json!({"schema": 1, "kind": STEP_KIND}).to_string(),
        );
        let why = refused(&[step, notes(json!({"labels": [label("step.json")]}))]);
        assert!(why.starts_with("notes.json: labels[0]: \"step.json\" is a step file, which states its own project and title"), "{why}");
    }

    #[test]
    fn a_file_that_is_no_input_is_refused() {
        let why = refused(&[named("list.html", "<html>no data</html>")]);
        assert!(
            why.starts_with("list.html: it is neither a report page lesscode wrote"),
            "{why}"
        );
        let why = refused(&[named("other.json", "{\"kind\": \"something\"}")]);
        assert!(why.contains("its kind is neither"), "{why}");
        let why = refused(&[
            named("check.html", CHECK),
            notes(json!({"labels": [label("check.html")], "colour": "red"})),
        ]);
        assert!(
            why.starts_with("notes.json: unknown field `colour`"),
            "{why}"
        );
    }

    fn labelled(more: Value) -> Named {
        let mut file = json!({"labels": [label("check.html")]});
        file.as_object_mut()
            .unwrap()
            .extend(more.as_object().unwrap().clone());
        notes(file)
    }

    fn set_of(inputs: &[Named]) -> Result<crate::dashboard::set::ReportSet, Refused> {
        let (entries, notes) = read(inputs)?;
        let tool = snapshot::Tool {
            name: "lesscode-core".into(),
            version: "test".into(),
        };
        build(entries, notes, &Narrow::default(), tool)
    }

    #[test]
    fn notes_stand_at_the_set_and_at_a_step_with_who_wrote_them() {
        let placed = json!({"notes": [
            {"about": "set", "text": "Six refactorings of one report.", "by": "the owner"},
            {"about": "1", "text": "Three mutants sit in glue code."},
        ]});
        let set = set_of(&[named("check.html", CHECK), labelled(placed)]).unwrap();
        let note = |n: &crate::dashboard::set::Note| (n.text.clone(), n.by.clone());
        let at_set: Vec<_> = set.notes.iter().map(note).collect();
        assert_eq!(
            at_set,
            vec![(
                "Six refactorings of one report.".to_owned(),
                Some("the owner".to_owned())
            )]
        );
        let at_step: Vec<_> = set.steps[0].notes.iter().map(note).collect();
        assert_eq!(
            at_step,
            vec![("Three mutants sit in glue code.".to_owned(), None)]
        );
    }

    #[test]
    fn a_note_about_a_step_that_is_not_there_is_refused() {
        let placed = json!({"notes": [{"about": "2", "text": "About nothing."}]});
        let why = set_of(&[named("check.html", CHECK), labelled(placed)])
            .unwrap_err()
            .to_string();
        assert!(why.starts_with("notes.json: notes[0]: it is about \"2\", which is neither the set nor a refactoring"), "{why}");
    }

    #[test]
    fn the_author_is_carried_and_without_one_the_set_holds_none() {
        let set = set_of(&[
            named("check.html", CHECK),
            labelled(json!({"author": "Marius Ciepluch"})),
        ])
        .unwrap();
        assert_eq!(set.author.as_deref(), Some("Marius Ciepluch"));
        let set = set_of(&[named("check.html", CHECK), labelled(json!({}))]).unwrap();
        assert_eq!(set.author, None);
    }

    /// A step file about the page's refactoring: the same project and commits.
    fn again(outcome: &str) -> Named {
        let step = json!({"schema": 1, "kind": STEP_KIND, "project": "drift-rdp", "title": "Display path again",
            "before": "949127d9dfa1663e5cff8acbf92052e17a24cd7a", "after": "ba2963bc5338f26b113af3cc104491cc467b4115",
            "outcome": outcome});
        named("again.json", step.to_string())
    }

    #[test]
    fn two_inputs_that_contradict_each_other_are_refused_with_both_files_and_what_differs() {
        let why = refused(&[
            named("check.html", CHECK),
            again("Rejected"),
            labelled(json!({})),
        ]);
        let expected = "check.html and again.json: both are about drift-rdp from commit 949127d9dfa1663e5cff8acbf92052e17a24cd7a \
            to ba2963bc5338f26b113af3cc104491cc467b4115, and their outcomes differ: \"Accepted\" in check.html, \"Rejected\" in again.json";
        assert_eq!(why, expected);
        let (entries, _) = read(&[
            named("check.html", CHECK),
            again("Accepted"),
            labelled(json!({})),
        ])
        .unwrap();
        assert_eq!(entries.len(), 2);
    }

    #[test]
    fn inputs_without_commits_are_not_compared() {
        let step = |outcome: &str, name: &str| {
            let file = json!({"schema": 1, "kind": STEP_KIND, "project": "p", "title": name, "outcome": outcome});
            named(name, file.to_string())
        };
        let (entries, _) = read(&[step("Accepted", "a.json"), step("Rejected", "b.json")]).unwrap();
        assert_eq!(entries.len(), 2);
    }

    #[test]
    fn an_input_that_cannot_be_read_as_text_is_refused() {
        let why = refused(&[named("picture.png", vec![0x89, 0x50, 0xff, 0xfe])]);
        assert_eq!(why, "picture.png: it is neither a report page lesscode wrote, nor a step file, nor a notes file: it is not text");
        let why = refused(&[
            named("check.html", CHECK),
            named(
                "notes.json",
                "{\"kind\": \"lesscode notes\", \"schema\": 2}",
            ),
        ]);
        assert_eq!(
            why,
            "notes.json: schema: 2 is not a format version of the notes file"
        );
    }
}
