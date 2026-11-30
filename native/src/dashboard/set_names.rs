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

use super::names::Names;
use super::set::{MetricRow, Refused, ReportSet, Step};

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
