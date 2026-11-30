//! A project shown by counts only: its names out of every step of a set.
//!
//! Governed by `.kiro/specs/report-set/design.md` (`dashboard::set_names`) and tasks 5.2 and 5.3;
//! requirements 3.1 to 3.4 and 3.7. The names of files, functions and types in the runs of all the
//! project's steps are numbered together through `dashboard::names`, so that one name has one
//! number in every step. Counts, lenses, faults per function and the drawing stay; repository and
//! branch go, and the code is marked withheld; a command of the project that measured a row is left
//! out. What a person wrote (a title, where an outcome is from, a detail, a custom metric, a reported
//! source, a note) is not rewritten: a function named `path` would turn "Display path" into
//! "Display function 47". The last search (task 5.3) decides about a name that stands in such a
//! text: refused when distinctive, warned when an everyday word.

use serde_json::Value;

use super::names::{stands_in, texts_of, Names};
use super::set::{MetricRow, Note, Refused, ReportSet, Step};

/// A name of a project shown by counts only that still stands in a text of the set.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Found {
    /// The part of the set, as a refusal names it: `notes[0]`, `steps[1].title`.
    pub place: String,
    pub word: String,
    /// The word stands in the page's own text, as `run` and `load` do.
    pub everyday: bool,
}

/// What stands for a command of the project that measured a row.
const COMMAND: &str = "a command of the project, left out";

/// Takes the names of `project` out of every step of it and gives them back, each once, in the
/// order of the alphabet. The project keeps its id and loses its name.
pub fn without_names(set: &mut ReportSet, project: &str) -> Result<Vec<String>, Refused> {
    let named = set.projects.iter_mut();
    let Some(entry) = named
        .into_iter()
        .find(|p| p.name.as_deref() == Some(project))
    else {
        return Err(Refused::Part {
            part: "projects".to_owned(),
            why: format!("no refactoring of the inputs is of the project {project}"),
        });
    };
    entry.name = None;
    entry.counts_only = true;
    let id = entry.id.clone();
    let mine = set.steps.iter().filter(|s| s.project == id);
    let names = Names::of(&mine.map(|s| &s.run).collect::<Vec<_>>());
    let tool = set.tool.name.clone();
    let mine = set.steps.iter_mut().filter(|s| s.project == id);
    mine.for_each(|step| step_without(step, &names, &tool));
    let mut left: Vec<String> = names.left().iter().map(|l| l.name.clone()).collect();
    left.sort();
    left.dedup();
    Ok(left)
}

/// One step of the project without the names of its run, its repository and its branch. The
/// tool that ran the step measured its rows; a step file's run names none, and the set's tool
/// stands for it.
fn step_without(step: &mut Step, names: &Names, set_tool: &str) {
    let ran = step.run.pointer("/tool/name").and_then(Value::as_str);
    let tool = ran.unwrap_or(set_tool).to_owned();
    let tool = tool.as_str();
    names.apply(&mut step.run);
    if let Some(subject) = step.run.get_mut("subject").and_then(Value::as_object_mut) {
        subject.remove("repository");
        subject.remove("branch");
    }
    step.code.repository = None;
    step.code.branch = None;
    step.code.withheld = true;
    step.metrics
        .iter_mut()
        .for_each(|row| source_without(row, names, tool));
}

/// A measured row's source is a command lesscode ran (`evidence-source`): one of the tool's keeps
/// its words without the project's files, one of the project's is left out. A reported row's
/// source is the author's text.
fn source_without(row: &mut MetricRow, names: &Names, tool: &str) {
    if row.evidence.as_deref() != Some("measured") {
        return;
    }
    if let Some(source) = &mut row.source {
        *source = if source.split(' ').next() == Some(tool) {
            names.files_out(source)
        } else {
            COMMAND.to_owned()
        };
    }
}

/// The texts of a step that a person or the project wrote, each with its part.
fn texts_of_step(step: &Step, at: &str) -> Vec<(String, String)> {
    let mut texts = vec![(format!("{at}.title"), step.title.clone())];
    let from = step.outcome_from.iter();
    texts.extend(from.map(|t| (format!("{at}.outcome_from"), t.clone())));
    texts.extend(texts_of_notes(&step.notes, &format!("{at}.notes")));
    for (j, row) in step.metrics.iter().enumerate() {
        let custom = row.custom.iter();
        let custom = custom.flat_map(|c| [c.label.clone(), c.definition.clone()]);
        let said = row.detail.iter().chain(&row.source).cloned().chain(custom);
        texts.extend(said.map(|t| (format!("{at}.metrics[{j}]"), t)));
    }
    let run = texts_of(&step.run).into_iter();
    texts.extend(run.map(|(pointer, t)| (format!("{at}.run{pointer}"), t)));
    texts
}

fn texts_of_notes(notes: &[Note], at: &str) -> Vec<(String, String)> {
    let each = notes.iter().enumerate();
    let both = each.flat_map(|(k, n)| n.by.iter().chain([&n.text]).map(move |t| (k, t)));
    both.map(|(k, t)| (format!("{at}[{k}]"), t.clone()))
        .collect()
}

/// Where the `names` of the project with the id `project` still stand as whole words: in the texts
/// of its own steps, in the notes of the set and in the file names of the inputs. Never in the
/// names of the format's parts, never in another project's steps. A name is everyday when it stands
/// as a whole word in `page`, the text of the page inside the binary.
pub fn names_in(set: &ReportSet, project: &str, names: &[String], page: &str) -> Vec<Found> {
    let mut texts = texts_of_notes(&set.notes, "notes");
    let inputs = set.inputs.iter().enumerate();
    texts.extend(inputs.map(|(i, input)| (format!("inputs[{i}].name"), input.name.clone())));
    for (i, step) in set.steps.iter().enumerate() {
        if step.project == project {
            texts.extend(texts_of_step(step, &format!("steps[{i}]")));
        }
    }
    let mut found: Vec<Found> = Vec::new();
    for (place, text) in texts {
        for word in names.iter().filter(|name| stands_in(&text, name)) {
            let again = found.iter().any(|f| f.place == place && &f.word == word);
            if !again {
                let (place, word) = (place.clone(), word.clone());
                let everyday = stands_in(page, &word);
                found.push(Found {
                    place,
                    word,
                    everyday,
                });
            }
        }
    }
    found
}

/// The last search before a set is written: the first distinctive name refuses the set, naming the
/// part and the word; everyday names are given back as warnings, and the set may be written.
pub fn last_search(
    set: &ReportSet,
    project: &str,
    names: &[String],
    page: &str,
) -> Result<Vec<Found>, Refused> {
    let found = names_in(set, project, names, page);
    if let Some(f) = found.iter().find(|f| !f.everyday) {
        return Err(Refused::Part {
            part: f.place.clone(),
            why: format!(
                "names \"{}\", a name of the project shown by counts only; word it another way",
                f.word
            ),
        });
    }
    Ok(found)
}

#[cfg(test)]
mod tests {
    use super::super::set::{check, read, write};
    use super::*;
    use serde_json::json;
    use std::collections::{BTreeMap, BTreeSet};

    const RUN: &str = include_str!("../../page/set-run.json");
    const PROJECT: &str = "drift-rdp";
    const BY_HAND: &str = "counted by hand in try_gpu";

    /// Two steps of one project: the second has lost the first file of the drawing, gained a
    /// function, and has a reported row whose source names a function.
    fn two_steps() -> ReportSet {
        let mut set = read(RUN).unwrap();
        let mut second = set.steps[0].clone();
        second.id = "2".to_owned();
        let before = &mut second.run["report"]["graph"]["before"]["files"];
        before.as_array_mut().unwrap().remove(0);
        let functions = before[1]["functions"].as_array_mut().unwrap();
        functions.push(json!("pick_first"));
        let row = second
            .metrics
            .iter_mut()
            .find(|r| r.dimension == "mutable-state");
        let row = row.unwrap();
        row.evidence = Some("reported".to_owned());
        row.source = Some(BY_HAND.to_owned());
        set.steps.push(second);
        set
    }

    /// The names of the drawing before the refactoring, file by file, in their places.
    fn drawn(step: &Step) -> Vec<String> {
        let files = step.run["report"]["graph"]["before"]["files"]
            .as_array()
            .unwrap();
        let mut names = Vec::new();
        for file in files {
            names.push(file["file"].as_str().unwrap().to_owned());
            let functions = file["functions"].as_array().unwrap();
            names.extend(functions.iter().map(|f| f.as_str().unwrap().to_owned()));
        }
        names
    }

    /// What a row counts: its dimension, metric, numbers and result.
    fn counted(step: &Step) -> Vec<Value> {
        let row = |r: &MetricRow| json!([r.dimension, r.metric, r.before, r.after, r.result]);
        step.metrics.iter().map(row).collect()
    }

    /// How many calls each drawing has, and how many rows of faults per function.
    fn calls(step: &Step) -> Vec<Option<usize>> {
        let report = &step.run["report"];
        let at = ["/graph/before/edges", "/graph/after/edges", "/functions"];
        let len = |p: &str| report.pointer(p).and_then(Value::as_array).map(Vec::len);
        at.iter().map(|p| len(p)).collect()
    }

    #[test]
    fn one_number_per_name_across_two_steps_and_the_counts_and_calls_kept() {
        let was = two_steps();
        let mut set = was.clone();
        let left = without_names(&mut set, PROJECT).unwrap();
        // One number per name, the same in both steps, and no two names with one number.
        let (mut number, mut name) = (BTreeMap::new(), BTreeMap::new());
        for (before, after) in was.steps.iter().zip(&set.steps) {
            for (n, with) in drawn(before).into_iter().zip(drawn(after)) {
                assert_ne!(n, with, "{n} was not taken out");
                assert_eq!(
                    number.entry(n.clone()).or_insert(with.clone()),
                    &with,
                    "{n}"
                );
                assert_eq!(name.entry(with).or_insert(n.clone()), &n);
            }
        }
        assert!(number["pick_first"].starts_with("function "));
        assert!(left.contains(&"pick_first".to_owned()));
        assert_eq!(left.len(), left.iter().collect::<BTreeSet<_>>().len());
        for (before, after) in was.steps.iter().zip(&set.steps) {
            assert_eq!(counted(before), counted(after));
            assert_eq!(calls(before), calls(after));
            // What a person wrote is left to the last search.
            assert_eq!(before.title, after.title);
            assert_eq!(before.notes, after.notes);
        }
        let row = set.steps[1]
            .metrics
            .iter()
            .find(|r| r.dimension == "mutable-state");
        assert_eq!(row.unwrap().source.as_deref(), Some(BY_HAND));
        check(&set).unwrap();
    }

    #[test]
    fn no_path_command_repository_or_branch_of_the_project_stays() {
        let mut set = two_steps();
        without_names(&mut set, PROJECT).unwrap();
        let p = &set.projects[0];
        assert_eq!((p.name.as_deref(), p.counts_only), (None, true));
        for step in &set.steps {
            assert_eq!(step.code.repository, None);
            assert_eq!(step.code.branch, None);
            assert!(step.code.withheld);
            // The commits stay: they name nothing of the project.
            assert!(step.code.after.is_some());
            let subject = &step.run["subject"];
            assert!(subject.get("repository").is_none() && subject.get("branch").is_none());
        }
        let text = write(&set).unwrap();
        for gone in [
            "drift-rdp",
            "D:/BuildArtifacts",
            "renderer-rework",
            "src-tauri",
            "cargo nextest",
            "display_path",
            "get_frame",
        ] {
            assert!(!text.contains(gone), "{gone} is still in the set");
        }
        // A command of the tool keeps its words; the project's is left out.
        let rows = &set.steps[0].metrics;
        let sources: Vec<_> = rows.iter().filter_map(|r| r.source.as_deref()).collect();
        assert!(sources.contains(&"lesscode-core deconvolute measure-scope"));
        assert!(sources.contains(&COMMAND));
    }

    const PAGE: &str = include_str!("../../page/run.html");

    /// The one-step set of drift-rdp, its names out, with a note about the set.
    fn counted_only(note: &str) -> (ReportSet, Vec<String>) {
        let mut set = read(RUN).unwrap();
        let names = without_names(&mut set, PROJECT).unwrap();
        set.notes = vec![Note {
            text: note.to_owned(),
            by: None,
        }];
        (set, names)
    }

    /// The fixture's own title, "Display path, 6 files", names the function `path`, an everyday
    /// word of the page; it is a warning in every test below.
    fn title() -> Found {
        Found {
            place: "steps[0].title".to_owned(),
            word: "path".to_owned(),
            everyday: true,
        }
    }

    #[test]
    fn a_note_with_a_distinctive_name_is_refused_with_the_word() {
        let (set, names) = counted_only("try_gpu falls back once on this machine.");
        let Err(Refused::Part { part, why }) = last_search(&set, "p1", &names, PAGE) else {
            panic!("a distinctive name in a note was let through");
        };
        assert_eq!(part, "notes[0]");
        assert!(why.contains("\"try_gpu\""), "{why}");
    }

    #[test]
    fn a_note_with_an_everyday_word_is_a_warning_and_the_set_is_written() {
        let note = "The first run of the tests took longer.";
        let (set, names) = counted_only(note);
        assert!(names.contains(&"run".to_owned()));
        let warned = last_search(&set, "p1", &names, PAGE).unwrap();
        let run = Found {
            place: "notes[0]".to_owned(),
            word: "run".to_owned(),
            everyday: true,
        };
        assert_eq!(warned, vec![run, title()]);
        let written = read(&write(&set).unwrap()).unwrap();
        assert_eq!(written.notes[0].text, note);
    }

    #[test]
    fn a_name_inside_a_longer_word_is_not_found() {
        let (set, names) = counted_only("The runtime grew; see the display_path_v2 notes.");
        assert_eq!(names_in(&set, "p1", &names, PAGE), vec![title()]);
    }

    #[test]
    fn a_distinctive_name_left_in_a_text_of_the_step_is_refused() {
        let (mut set, names) = counted_only("");
        set.notes.clear();
        set.steps[0].title = "Display path, after get_display_path".to_owned();
        let Err(Refused::Part { part, why }) = last_search(&set, "p1", &names, PAGE) else {
            panic!("a distinctive name in a title was let through");
        };
        assert_eq!(part, "steps[0].title");
        assert!(why.contains("\"get_display_path\""), "{why}");
        // In a text of the run that is the project's, and in the name of an input. The last
        // sentence of a refused run is the project's; that of an accepted one is the tool's.
        let (mut set, _) = counted_only("");
        set.steps[0].run["outcome_detail"] = json!("worth_trying_gpu was kept");
        let at = "steps[0].run/outcome_detail";
        let found = |set: &ReportSet| names_in(set, "p1", &names, PAGE);
        assert!(!found(&set).iter().any(|f| f.place == at));
        set.steps[0].run["exit_code"] = json!(1);
        assert!(found(&set).iter().any(|f| f.place == at));
        set.inputs[0].name = "share_source.html".to_owned();
        let found = names_in(&set, "p1", &names, PAGE);
        assert!(found.iter().any(|f| f.place == "inputs[0].name"));
    }

    #[test]
    fn the_parts_of_the_format_and_another_projects_steps_are_not_searched() {
        // `run` is the name of a part of every step; it is no text.
        let (mut set, names) = counted_only("");
        set.notes.clear();
        assert_eq!(names_in(&set, "p1", &names, PAGE), vec![title()]);
        // A step of another project may name what it likes.
        set.steps[0].title = "try_gpu".to_owned();
        assert_eq!(names_in(&set, "p2", &names, PAGE), vec![]);
    }

    #[test]
    fn another_project_keeps_its_names_and_an_unknown_one_is_refused() {
        let mut set = two_steps();
        set.projects.push(super::super::set::Project {
            id: "p2".to_owned(),
            name: Some("other".to_owned()),
            counts_only: false,
        });
        set.steps[1].project = "p2".to_owned();
        let was = set.clone();
        without_names(&mut set, PROJECT).unwrap();
        assert_eq!(set.steps[1], was.steps[1]);
        assert_eq!(set.projects[1], was.projects[1]);
        let mut set = was.clone();
        let Err(Refused::Part { part, why }) = without_names(&mut set, "unknown") else {
            panic!("a project of no refactoring was taken");
        };
        assert_eq!(part, "projects");
        assert!(why.contains("unknown"), "{why}");
        assert_eq!(set, was);
    }
}
