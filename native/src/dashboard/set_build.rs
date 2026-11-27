//! Building a report set from inputs that are already read.
//!
//! Governed by `.kiro/specs/report-set/design.md` (`dashboard::set`, `build`, as amended
//! 2026-11-27) and task 3.2. `build` does no input or output and reads no clock: "as of" is the end
//! of the newest input's run, and the same inputs give the same set. The refactorings stand in the
//! order the inputs were named, a narrowed set keeps some of them and numbers them from 1, and every
//! dimension appears as metric rows or as one row "not measured".

use std::collections::BTreeSet;

use serde_json::Value;

use super::set::{
    check, Carried, Code, Input, MetricRow, ModelUse, Note, Project, Refused, ReportSet, Step,
    DIMENSIONS, FORMAT, GROUPS, KIND,
};
use super::snapshot::Tool;
use super::vocabulary;

/// One refactoring as its input gives it: a report page or a step file, already read, with its
/// rows named by the vocabulary.
#[derive(Debug, Clone, PartialEq)]
pub struct Entry {
    pub input: Input,
    /// The project's name, from the label of a page or from the step file.
    pub project: String,
    pub title: String,
    pub judged: bool,
    pub outcome_from: Option<String>,
    pub code: Code,
    pub metrics: Vec<MetricRow>,
    pub model: Option<ModelUse>,
    /// The run as the input holds it; it is cut down here.
    pub run: Value,
}

/// A note of the notes file: about the set (`"set"`), or about the refactoring at a place among
/// the inputs, counted from 1.
#[derive(Debug, Clone, PartialEq)]
pub struct PlacedNote {
    pub about: String,
    pub text: String,
    pub by: Option<String>,
}

/// The notes file, read.
#[derive(Debug, Clone, PartialEq)]
pub struct Notes {
    pub input: Input,
    pub author: Option<String>,
    pub notes: Vec<PlacedNote>,
}

/// Which refactorings a narrowed set keeps (Requirement 12): those of one project, the one at a
/// place among the inputs, or one that satisfies both. Neither: all of them.
#[derive(Debug, Clone, Default, PartialEq)]
pub struct Narrow {
    pub project: Option<String>,
    pub step: Option<usize>,
}

/// The parts of a run that a set does not keep (data model, "The report set (version 1)").
const LEFT_OUT: [&str; 4] = ["stages", "copies", "commands", "writes_in_repository"];

/// The terms the page prints for a drawing, by where the run holds that drawing.
const DRAWN: [(&str, &[&str]); 3] = [
    (
        "/report/graph",
        &[
            "call-graph",
            "function-count",
            "call-edges",
            "cross-file-call-edges",
        ],
    ),
    (
        "/report/shapes",
        &[
            "mutable-state",
            "state-space",
            "representable-states",
            "reachable-states",
            "tested-states",
        ],
    ),
    (
        "/report/functions",
        &[
            "test-strength",
            "mutant",
            "mutants-killed",
            "functions-without-killed-mutant",
        ],
    ),
];

fn refuse<T>(part: impl Into<String>, why: impl Into<String>) -> Result<T, Refused> {
    Err(Refused::Part {
        part: part.into(),
        why: why.into(),
    })
}

/// The run cut down to what a set keeps; its lens rows are held as metric rows beside it.
fn cut(mut run: Value) -> Value {
    if let Some(map) = run.as_object_mut() {
        LEFT_OUT.iter().for_each(|key| drop(map.remove(*key)));
    }
    if let Some(faults) = run.get_mut("faults").and_then(Value::as_object_mut) {
        faults.remove("example");
    }
    if let Some(report) = run.get_mut("report").and_then(Value::as_object_mut) {
        report.insert("lenses".to_owned(), Value::Array(Vec::new()));
    }
    run
}

fn not_measured(dimension: &str) -> MetricRow {
    MetricRow {
        dimension: dimension.to_owned(),
        metric: None,
        custom: None,
        detail: None,
        before: None,
        after: None,
        expected: None,
        result: "not measured".to_owned(),
        evidence: None,
        source: None,
    }
}

/// The rows as given, and one row "not measured" for each dimension they do not name.
fn every_dimension(mut rows: Vec<MetricRow>) -> Vec<MetricRow> {
    let missing = DIMENSIONS
        .iter()
        .filter(|d| !rows.iter().any(|r| r.dimension == **d));
    let missing: Vec<MetricRow> = missing.map(|d| not_measured(d)).collect();
    rows.extend(missing);
    rows
}

/// Whether the run holds a drawing at `at`.
fn has(run: &Value, at: &str) -> bool {
    match run.pointer(at) {
        None | Some(Value::Null) => false,
        Some(Value::Array(items)) => !items.is_empty(),
        Some(_) => true,
    }
}

/// The terms a set's steps use: the groups and dimensions, the metrics of the rows, and the terms
/// of the drawings the steps have.
fn used(steps: &[Step]) -> BTreeSet<String> {
    let mut used: BTreeSet<String> = GROUPS
        .iter()
        .chain(&DIMENSIONS)
        .map(|t| t.to_string())
        .collect();
    for step in steps {
        let rows = step.metrics.iter();
        used.extend(
            rows.flat_map(|r| [Some(&r.dimension), r.metric.as_ref()])
                .flatten()
                .cloned(),
        );
        let drawn = DRAWN.iter().filter(|(at, _)| has(&step.run, at));
        used.extend(drawn.flat_map(|(_, terms)| terms.iter().map(|t| t.to_string())));
    }
    used
}

/// The places (from 1) of the refactorings that a narrowed set keeps, or a refusal naming what
/// was named and not found.
fn kept(entries: &[Entry], narrow: &Narrow) -> Result<Vec<usize>, Refused> {
    if let Some(project) = &narrow.project {
        if !entries.iter().any(|e| &e.project == project) {
            return refuse(
                "--only-project",
                format!("no input is about the project {project}"),
            );
        }
    }
    if let Some(step) = narrow.step {
        if !(1..=entries.len()).contains(&step) {
            let why = format!(
                "there is no refactoring at place {step}; the inputs hold {}",
                entries.len()
            );
            return refuse("--only-step", why);
        }
    }
    let project = |e: &Entry| narrow.project.as_ref().is_none_or(|p| &e.project == p);
    let places = (1..=entries.len()).filter(|p| narrow.step.is_none_or(|s| s == *p));
    let places: Vec<usize> = places.filter(|p| project(&entries[p - 1])).collect();
    if places.is_empty() {
        return refuse(
            "--only-project and --only-step",
            "no refactoring satisfies both",
        );
    }
    Ok(places)
}

/// Every note names the set or a place among the inputs.
fn placed(notes: &Notes, count: usize) -> Result<(), Refused> {
    for (k, note) in notes.notes.iter().enumerate() {
        let place = note.about.parse::<usize>().ok();
        if note.about != "set" && !place.is_some_and(|p| (1..=count).contains(&p)) {
            let why = format!(
                "it is about {:?}, which is neither the set nor a refactoring among the inputs",
                note.about
            );
            return refuse(format!("{}: notes[{k}]", notes.input.name), why);
        }
    }
    Ok(())
}

fn about(notes: Option<&Notes>, place: &str) -> Vec<Note> {
    let all = notes.into_iter().flat_map(|n| n.notes.iter());
    let mine = all.filter(|n| n.about == place);
    mine.map(|n| Note {
        text: n.text.clone(),
        by: n.by.clone(),
    })
    .collect()
}

/// The id of the project named `name`; a project not seen before gets the next number.
fn project_id(projects: &mut Vec<Project>, name: &str) -> String {
    if let Some(p) = projects.iter().find(|p| p.name.as_deref() == Some(name)) {
        return p.id.clone();
    }
    let id = format!("p{}", projects.len() + 1);
    projects.push(Project {
        id: id.clone(),
        name: Some(name.to_owned()),
        counts_only: false,
    });
    id
}

/// The refactoring of `entry` as the step numbered `number`.
fn step(entry: Entry, number: usize, project: String, notes: Vec<Note>) -> Step {
    Step {
        id: number.to_string(),
        project,
        title: entry.title,
        judged: entry.judged,
        outcome_from: entry.outcome_from,
        notes,
        code: entry.code,
        metrics: every_dimension(entry.metrics),
        model: entry.model,
        run: cut(entry.run),
    }
}

/// Builds a set from inputs that are already read, in the order they were named.
pub fn build(
    entries: Vec<Entry>,
    notes: Option<Notes>,
    narrow: &Narrow,
    tool: Tool,
) -> Result<ReportSet, Refused> {
    if entries.is_empty() {
        return refuse("inputs", "no report page and no step file was given");
    }
    if let Some(notes) = &notes {
        placed(notes, entries.len())?;
    }
    let vocabulary = vocabulary::bundled().or_else(|e| refuse("vocabulary", e.to_string()))?;
    let narrowed = narrow != &Narrow::default();
    let mut projects: Vec<Project> = Vec::new();
    let mut inputs: Vec<Input> = notes.iter().map(|n| n.input.clone()).collect();
    let mut steps = Vec::new();
    for (i, place) in kept(&entries, narrow)?.into_iter().enumerate() {
        let entry = entries[place - 1].clone();
        let project = project_id(&mut projects, &entry.project);
        let notes = about(notes.as_ref(), &place.to_string());
        inputs.push(entry.input.clone());
        steps.push(step(entry, i + 1, project, notes));
    }
    let set = ReportSet {
        schema: FORMAT,
        kind: KIND.to_owned(),
        tool,
        as_of: inputs.iter().filter_map(|i| i.ended.clone()).max(),
        author: notes.as_ref().and_then(|n| n.author.clone()),
        vocabulary: Carried {
            file: vocabulary::FILE.to_owned(),
            sha256: vocabulary::sha256(),
            terms: vocabulary.carried(&used(&steps)),
        },
        inputs,
        projects,
        notes: if narrowed {
            Vec::new()
        } else {
            about(notes.as_ref(), "set")
        },
        steps,
    };
    check(&set)?;
    Ok(set)
}

#[cfg(test)]
mod tests {
    use super::super::set::{read, write, InputKind};
    use super::*;
    use serde_json::json;

    const SIX: &str = include_str!("../../page/set-six.json");
    const PROJECT: &str = include_str!("../../page/set-project.json");
    const RUN: &str = include_str!("../../page/set-run.json");

    /// The inputs a fixed set was made from, as `set_inputs` hands them over. A project shown by
    /// counts only gets a stand-in name; leaving names out is group 5's.
    fn inputs_of(set: &ReportSet) -> (Vec<Entry>, Option<Notes>) {
        let mut placed: Vec<PlacedNote> = Vec::new();
        let note = |about: &str, n: &Note| PlacedNote {
            about: about.to_owned(),
            text: n.text.clone(),
            by: n.by.clone(),
        };
        placed.extend(set.notes.iter().map(|n| note("set", n)));
        let given = set.inputs.iter().filter(|i| i.kind != InputKind::Notes);
        let entries = set.steps.iter().zip(given).map(|(s, input)| {
            placed.extend(s.notes.iter().map(|n| note(&s.id, n)));
            let project = set.projects.iter().find(|p| p.id == s.project).unwrap();
            Entry {
                input: input.clone(),
                project: project
                    .name
                    .clone()
                    .unwrap_or_else(|| format!("stand-in {}", project.id)),
                title: s.title.clone(),
                judged: s.judged,
                outcome_from: s.outcome_from.clone(),
                code: s.code.clone(),
                metrics: s.metrics.clone(),
                model: s.model.clone(),
                run: s.run.clone(),
            }
        });
        let entries = entries.collect();
        let notes = set.inputs.iter().find(|i| i.kind == InputKind::Notes);
        let notes = notes.map(|input| Notes {
            input: input.clone(),
            author: set.author.clone(),
            notes: placed,
        });
        (entries, notes)
    }

    fn built(text: &str, narrow: Narrow) -> Result<ReportSet, Refused> {
        let set = read(text).unwrap();
        let (entries, notes) = inputs_of(&set);
        build(entries, notes, &narrow, set.tool)
    }

    fn entry(run_ended: &str, project: &str) -> Entry {
        let set = read(RUN).unwrap();
        let (mut entries, _) = inputs_of(&set);
        let mut e = entries.remove(0);
        e.input.ended = Some(run_ended.to_owned());
        e.project = project.to_owned();
        e
    }

    #[test]
    fn the_inputs_of_the_fixed_sets_give_them_again_at_the_three_widths() {
        let mut six = read(SIX).unwrap();
        six.projects[0].name = Some("stand-in p1".to_owned());
        six.projects[0].counts_only = false;
        assert_eq!(built(SIX, Narrow::default()).unwrap(), six);
        let project = Narrow {
            project: Some("drift-rdp".to_owned()),
            step: None,
        };
        assert_eq!(built(SIX, project).unwrap(), read(PROJECT).unwrap());
        let mut one = built(
            SIX,
            Narrow {
                project: None,
                step: Some(6),
            },
        )
        .unwrap();
        let run = read(RUN).unwrap();
        assert_eq!(one.steps[0].run, cut(six.steps[5].run.clone()));
        one.steps[0].run = run.steps[0].run.clone();
        assert_eq!(
            one, run,
            "the one-refactoring set, apart from how far the prototype cut its run"
        );
    }

    #[test]
    fn the_carried_terms_are_the_report_terms_groups_dimensions_metrics_and_drawings() {
        let one = built(RUN, Narrow::default()).unwrap();
        let carried: Vec<&str> = one.vocabulary.terms.keys().map(String::as_str).collect();
        for drawn in [
            "cross-file-call-edges",
            "mutant",
            "functions-without-killed-mutant",
            "verdict",
            "cost",
        ] {
            assert!(carried.contains(&drawn), "{drawn}");
        }
        assert!(!carried.contains(&"state-space"), "the step has no shapes");
        assert_eq!(one.vocabulary.terms, read(RUN).unwrap().vocabulary.terms);
    }

    #[test]
    fn steps_stand_in_the_order_named_and_projects_in_the_order_they_first_appear() {
        let set = built(SIX, Narrow::default()).unwrap();
        let ids: Vec<&str> = set.steps.iter().map(|s| s.id.as_str()).collect();
        assert_eq!(ids, ["1", "2", "3", "4", "5", "6"]);
        let projects: Vec<&str> = set.steps.iter().map(|s| s.project.as_str()).collect();
        assert_eq!(projects, ["p1", "p1", "p2", "p3", "p2", "p2"]);
        let one = build(
            vec![entry("2026-11-01T10:00:00Z", "a")],
            None,
            &Narrow::default(),
            set.tool.clone(),
        )
        .unwrap();
        assert_eq!(
            (one.steps.len(), one.inputs.len(), one.as_of.as_deref()),
            (1, 1, Some("2026-11-01T10:00:00Z"))
        );
    }

    #[test]
    fn as_of_is_the_end_of_the_newest_run_and_the_same_inputs_give_the_same_bytes() {
        let tool = read(RUN).unwrap().tool;
        let entries = vec![
            entry("2026-11-02T08:00:00Z", "a"),
            entry("2026-11-03T07:00:00Z", "b"),
            entry("2026-11-01T09:00:00Z", "a"),
        ];
        let first = build(entries.clone(), None, &Narrow::default(), tool.clone()).unwrap();
        assert_eq!(first.as_of.as_deref(), Some("2026-11-03T07:00:00Z"));
        let again = build(entries, None, &Narrow::default(), tool).unwrap();
        assert_eq!(write(&first).unwrap(), write(&again).unwrap());
    }

    #[test]
    fn a_dimension_without_values_is_one_row_not_measured() {
        let mut e = entry("2026-11-01T10:00:00Z", "a");
        e.metrics
            .retain(|r| r.dimension == "size" || r.dimension == "behaviour-preservation");
        let stated: BTreeSet<String> = e.metrics.iter().map(|r| r.dimension.clone()).collect();
        assert_eq!(stated.len(), 2);
        let set = build(vec![e], None, &Narrow::default(), read(RUN).unwrap().tool).unwrap();
        let rows = &set.steps[0].metrics;
        for d in DIMENSIONS {
            let mine: Vec<&MetricRow> = rows.iter().filter(|r| r.dimension == d).collect();
            assert!(!mine.is_empty(), "{d}");
            if !stated.contains(d) {
                assert_eq!(mine, [&not_measured(d)], "{d}");
            }
        }
    }

    #[test]
    fn a_refused_step_enters_like_any_other_and_the_run_is_cut_down() {
        let mut e = entry("2026-11-01T10:00:00Z", "a");
        e.run["exit_code"] = json!(3);
        e.run["report"]["refusal"] = json!({"reasons": ["a measure got worse"]});
        e.run["report"]["lenses"] = json!([{"lens": "Size"}]);
        e.run["stages"] = json!([]);
        e.run["commands"] = json!([["cargo", "test"]]);
        e.run["faults"]["example"] = json!({"file": "a.rs"});
        let set = build(vec![e], None, &Narrow::default(), read(RUN).unwrap().tool).unwrap();
        let run = &set.steps[0].run;
        assert_eq!(
            run["report"]["refusal"]["reasons"][0],
            "a measure got worse"
        );
        assert_eq!(run["report"]["lenses"], json!([]));
        assert!(run.get("stages").is_none() && run.get("commands").is_none());
        assert!(run["faults"].get("example").is_none());
    }

    #[test]
    fn a_narrowed_set_numbers_from_one_keeps_its_notes_and_leaves_out_the_sets() {
        let set = built(
            SIX,
            Narrow {
                project: Some("drift-rdp".to_owned()),
                step: None,
            },
        )
        .unwrap();
        assert_eq!(
            set.steps.iter().map(|s| s.id.as_str()).collect::<Vec<_>>(),
            ["1", "2", "3"]
        );
        assert!(set.notes.is_empty());
        assert_eq!(
            set.steps[2].notes.len(),
            1,
            "the note about the sixth input moves with it"
        );
        assert_eq!(built(SIX, Narrow::default()).unwrap().notes.len(), 2);
    }

    #[test]
    fn a_name_that_matches_nothing_and_a_note_about_no_step_are_refused() {
        let part = |r: Result<ReportSet, Refused>| match r {
            Err(Refused::Part { part, .. }) => part,
            Ok(_) => panic!("the set was built"),
        };
        let project = |p: &str| Narrow {
            project: Some(p.to_owned()),
            step: None,
        };
        assert_eq!(
            part(built(SIX, project("no-such-project"))),
            "--only-project"
        );
        assert_eq!(
            part(built(
                SIX,
                Narrow {
                    project: None,
                    step: Some(7)
                }
            )),
            "--only-step"
        );
        assert_eq!(
            part(built(
                SIX,
                Narrow {
                    project: None,
                    step: Some(0)
                }
            )),
            "--only-step"
        );
        let both = Narrow {
            project: Some("lesscode".to_owned()),
            step: Some(6),
        };
        assert_eq!(part(built(SIX, both)), "--only-project and --only-step");
        let set = read(RUN).unwrap();
        let (entries, mut notes) = inputs_of(&set);
        notes.as_mut().unwrap().notes[0].about = "2".to_owned();
        assert_eq!(
            part(build(entries, notes, &Narrow::default(), set.tool)),
            "notes.json: notes[0]"
        );
        assert_eq!(
            part(build(
                Vec::new(),
                None,
                &Narrow::default(),
                read(RUN).unwrap().tool
            )),
            "inputs"
        );
    }
}
