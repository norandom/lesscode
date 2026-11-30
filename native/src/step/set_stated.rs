//! A step file: a refactoring stated by hand, as an input of a set.
//!
//! Governed by `.kiro/specs/report-set/design.md` (`set_inputs`, `StepFile`, as amended
//! 2026-11-27, D13) and task 4.2. A step file names its metrics by term id, or states a custom
//! metric with its dimension, label and definition. Everything in it is marked as reported, and the
//! refactoring is not judged in the set. Where the file names two receipts of `deconvolute
//! measure-scope`, the drawing and the rows of the call graph are taken from them and are measured,
//! not reported. The file of `step check --measures` is a different file and does not change.

use serde::Deserialize;
use serde_json::{json, Map, Value};

use super::check_handed::shapes;
use crate::dashboard::report::{Protection, TypeShapes};
use crate::dashboard::set::{Code, Input, InputKind, MetricRow, ModelUse, Refused, ENDPOINT};
use crate::dashboard::set_build::Entry;
use crate::dashboard::set_map::{stated_rows, StatedMetric};
use crate::dashboard::{snapshot, vocabulary};
use crate::receipt::sha256_hex;

/// The version of the step file's format.
pub const STEP_FORMAT: u32 = 1;
/// Where the rows of the call graph are from, when receipts give them.
const FROM_RECEIPTS: &str = "lesscode-core deconvolute measure-scope, from its receipts";
/// The rows of the call graph a receipt gives, by the key of its total.
const CALL_GRAPH: [(&str, &str); 3] = [
    ("function-count", "functions"),
    ("call-edges", "edges"),
    ("coupled-file-pairs", "module_hops"),
];
/// The order of the dimensions in the tool's report, which a page input gives its rows in.
const ORDER: [&str; 6] = [
    "size",
    "call-graph",
    "mutable-state",
    "function-complexity",
    "behaviour-preservation",
    "test-strength",
];

#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
struct StepFile {
    schema: u32,
    /// Told by `set_inputs` before the file is read as a step file.
    #[serde(rename = "kind")]
    _kind: String,
    project: String,
    title: String,
    /// The commits compared.
    before: Option<String>,
    after: Option<String>,
    branch: Option<String>,
    uncommitted: Option<bool>,
    outcome: Option<String>,
    /// Where the outcome is from, such as a verdict file or a research entry.
    outcome_from: Option<String>,
    #[serde(default)]
    metrics: Vec<StatedMetric>,
    #[serde(default)]
    shapes: Vec<TypeShapes>,
    /// Planted faults per function.
    #[serde(default)]
    functions: Vec<Protection>,
    /// Receipts of `deconvolute measure-scope`, where the file says they are.
    scope_before: Option<String>,
    scope_after: Option<String>,
    seconds: Option<f64>,
    /// Absent: no model's output went in.
    model: Option<ModelUse>,
}

fn refuse<T>(part: impl Into<String>, why: impl Into<String>) -> Result<T, Refused> {
    Err(Refused::Part {
        part: part.into(),
        why: why.into(),
    })
}

/// One side of the drawing and its three totals, from a receipt of `measure-scope`. A function the
/// receipt counts and does not name is drawn too.
fn side_of(receipt: &Value, at: &str) -> Result<(Value, Map<String, Value>), Refused> {
    let (Some(files), Some(edges), Some(total)) = (
        receipt["files"].as_object(),
        receipt["edges"].as_array(),
        receipt["total"].as_object(),
    ) else {
        return refuse(
            at,
            "it is no receipt of measure-scope: files, edges or total is missing",
        );
    };
    let mut drawn = Vec::new();
    for (file, counted) in files {
        let named = counted["names"].as_array().into_iter().flatten();
        let mut names: Vec<Value> = named.filter(|n| n.is_string()).cloned().collect();
        let count = counted["functions"].as_u64().unwrap_or_default() as usize;
        let unnamed = (names.len()..count).map(|i| Value::from(format!("(not named {})", i + 1)));
        names.extend(unnamed.collect::<Vec<_>>());
        drawn.push(json!({"file": file, "functions": names}));
    }
    Ok((json!({"files": drawn, "edges": edges}), total.clone()))
}

/// The rows of the call graph from the totals of the two receipts.
fn call_graph(
    before: &Map<String, Value>,
    after: &Map<String, Value>,
    name: &str,
) -> Result<Vec<MetricRow>, Refused> {
    let mut rows = Vec::new();
    for (metric, key) in CALL_GRAPH {
        let count = |total: &Map<String, Value>| total.get(key).and_then(Value::as_u64);
        let (Some(b), Some(a)) = (count(before), count(after)) else {
            let why = format!("a receipt of the scope measure gives no total of {key}");
            return refuse(name, why);
        };
        let result = match a.cmp(&b) {
            std::cmp::Ordering::Less => "as expected",
            std::cmp::Ordering::Equal => "unchanged",
            std::cmp::Ordering::Greater => "not as expected",
        };
        rows.push(MetricRow {
            dimension: "call-graph".to_owned(),
            metric: Some(metric.to_owned()),
            custom: None,
            detail: None,
            before: Some(b.into()),
            after: Some(a.into()),
            expected: Some("decrease".to_owned()),
            result: result.to_owned(),
            evidence: Some("measured".to_owned()),
            source: Some(FROM_RECEIPTS.to_owned()),
        });
    }
    Ok(rows)
}

/// The drawing and the rows of the call graph, where the file names both receipts.
fn from_receipts(
    file: &StepFile,
    name: &str,
    beside: &dyn Fn(&str) -> Result<Vec<u8>, String>,
) -> Result<Option<(Value, Vec<MetricRow>)>, Refused> {
    let read = |key: &str, place: &str| -> Result<(Value, Map<String, Value>), Refused> {
        let at = format!("{name}: {key}");
        let bytes = beside(place).or_else(|why| refuse(&at, format!("{place}: {why}")))?;
        let receipt =
            serde_json::from_slice(&bytes).or_else(|e| refuse(&at, format!("{place}: {e}")))?;
        side_of(&receipt, &at)
    };
    let (before, after) = match (&file.scope_before, &file.scope_after) {
        (None, None) => return Ok(None),
        (Some(before), Some(after)) => (read("scope_before", before)?, read("scope_after", after)?),
        _ => {
            return refuse(
                name,
                "it names one receipt of the scope measure; the drawing takes both",
            )
        }
    };
    if file.metrics.iter().any(|m| {
        m.dimension.as_deref() == Some("call-graph")
            || m.metric
                .as_ref()
                .is_some_and(|id| CALL_GRAPH.iter().any(|(metric, _)| metric == id))
    }) {
        return refuse(name, "it states rows of the call graph and names receipts of the scope measure, which give those rows");
    }
    let rows = call_graph(&before.1, &after.1, name)?;
    Ok(Some((json!({"before": before.0, "after": after.0}), rows)))
}

/// The run a step file stands for, in the format of the tool's runs.
fn run_of(file: &StepFile, graph: Value) -> Value {
    json!({
        "schema": snapshot::SCHEMA,
        "command": "stated in a step file",
        "ended": true,
        "outcome": file.outcome,
        "exit_code": null,
        "seconds": file.seconds,
        "subject": {"branch": file.branch, "commit": file.after, "compared_with": file.before},
        "faults": {},
        "report": {"lenses": [], "functions": file.functions, "refusal": null, "graph": graph, "shapes": file.shapes},
        "next": [],
    })
}

/// What a step file states, checked: the parts, the shapes and the endpoint check's verdict.
fn checked(name: &str, value: &Value) -> Result<StepFile, Refused> {
    let file = StepFile::deserialize(value).or_else(|e| refuse(name, e.to_string()))?;
    if file.schema != STEP_FORMAT {
        let why = format!("{} is not a format version of the step file", file.schema);
        return refuse(format!("{name}: schema"), why);
    }
    for (key, text) in [("project", &file.project), ("title", &file.title)] {
        if text.trim().is_empty() {
            return refuse(format!("{name}: {key}"), "the part is empty");
        }
    }
    for (k, of) in file.shapes.iter().enumerate() {
        shapes(of).or_else(|why| refuse(format!("{name}: shapes[{k}]"), why))?;
    }
    let verdict = file
        .model
        .as_ref()
        .and_then(|m| m.check.as_ref())
        .map(|c| c.verdict.as_str());
    if let Some(word) = verdict.filter(|word| !ENDPOINT.contains(word)) {
        let why = format!("{word:?} is not a verdict of the endpoint check");
        return refuse(format!("{name}: model.check.verdict"), why);
    }
    Ok(file)
}

/// The refactoring a step file states. `beside` gives the bytes of a file the step file names, by
/// the place it gives.
pub fn stated(
    name: &str,
    bytes: &[u8],
    value: &Value,
    beside: &dyn Fn(&str) -> Result<Vec<u8>, String>,
) -> Result<Entry, Refused> {
    let file = checked(name, value)?;
    let v = vocabulary::bundled().or_else(|e| refuse("vocabulary", e.to_string()))?;
    let mut metrics = stated_rows(v, &file.metrics, name)?;
    let (graph, drawn) = from_receipts(&file, name, beside)?.unzip();
    metrics.extend(drawn.into_iter().flatten());
    let place = |r: &MetricRow| ORDER.iter().position(|d| *d == r.dimension);
    metrics.sort_by_key(place);
    Ok(Entry {
        input: Input {
            name: name.to_owned(),
            sha256: sha256_hex(bytes),
            kind: InputKind::StepFile,
            ended: None,
        },
        project: file.project.clone(),
        title: file.title.clone(),
        judged: false,
        outcome_from: file.outcome_from.clone(),
        code: Code {
            repository: None,
            branch: file.branch.clone(),
            before: file.before.clone(),
            after: file.after.clone(),
            uncommitted: file.uncommitted,
            withheld: false,
        },
        metrics,
        model: file.model.clone(),
        run: run_of(&file, graph.unwrap_or(Value::Null)),
    })
}

#[cfg(test)]
mod tests {
    use super::super::set_inputs::{read, Named, NOTES_KIND};
    use super::*;
    use crate::dashboard::set::read as read_set;
    use crate::dashboard::set_build::{build, Narrow};

    const STEP: &str = include_str!("../../tests/fixtures/report_set/step-shared-frame.json");
    const BEFORE: &[u8] = include_bytes!("../../tests/fixtures/report_set/sf-before.json");
    const AFTER: &[u8] = include_bytes!("../../tests/fixtures/report_set/sf-after.json");
    const CHECK: &[u8] = include_bytes!("../../tests/fixtures/report_set/check.html");
    /// The six refactorings of the progress report, as the accepted prototype made them (R202).
    const SIX: &str = include_str!("../../page/set-six.json");

    fn receipts(place: &str) -> Result<Vec<u8>, String> {
        match place {
            "sf-before.json" => Ok(BEFORE.to_vec()),
            "sf-after.json" => Ok(AFTER.to_vec()),
            other => Err(format!("no file {other}")),
        }
    }

    fn step(change: impl FnOnce(&mut Value)) -> Value {
        let mut value: Value = serde_json::from_str(STEP).unwrap();
        change(&mut value);
        value
    }

    fn entry(value: &Value) -> Result<Entry, Refused> {
        stated("step.json", value.to_string().as_bytes(), value, &receipts)
    }

    fn why(change: impl FnOnce(&mut Value)) -> String {
        entry(&step(change)).unwrap_err().to_string()
    }

    #[test]
    fn a_stated_step_is_the_step_the_prototype_made() {
        let entry = entry(&step(|_| {})).unwrap();
        let six = read_set(SIX).unwrap();
        let want = six
            .steps
            .iter()
            .find(|s| s.title == "SharedFrame, one type")
            .unwrap();
        assert_eq!(entry.project, "drift-rdp");
        assert_eq!(
            (entry.judged, entry.input.kind, &entry.input.ended),
            (false, InputKind::StepFile, &None)
        );
        let set = build(vec![entry], None, &Narrow::default(), six.tool.clone()).unwrap();
        let step = &set.steps[0];
        assert_eq!(
            (&step.title, &step.outcome_from, &step.model),
            (&want.title, &want.outcome_from, &want.model)
        );
        assert_eq!(step.code, want.code);
        assert_eq!(step.metrics, want.metrics);
        assert_eq!(step.run, want.run);
        assert_eq!(set.as_of, None);
    }

    fn entry_without_receipts() -> Entry {
        let value = step(|v| {
            let map = v.as_object_mut().unwrap();
            map.remove("scope_before");
            map.remove("scope_after");
        });
        entry(&value).unwrap()
    }

    #[test]
    fn what_a_step_file_states_is_reported_and_what_the_receipts_give_is_measured() {
        let entry = entry(&step(|_| {})).unwrap();
        for row in &entry.metrics {
            let from_receipts = row.dimension == "call-graph";
            let evidence = if from_receipts {
                "measured"
            } else {
                "reported"
            };
            assert_eq!(row.evidence.as_deref(), Some(evidence), "{row:?}");
            assert_eq!(row.source.as_deref() == Some(FROM_RECEIPTS), from_receipts);
        }
        let without = entry_without_receipts();
        assert_eq!(without.run["report"]["graph"], Value::Null);
        assert!(without
            .metrics
            .iter()
            .all(|r| r.evidence.as_deref() == Some("reported")));
    }

    #[test]
    fn a_function_a_receipt_counts_and_does_not_name_is_drawn() {
        let mut receipt: Value = serde_json::from_slice(AFTER).unwrap();
        let file = "src-tauri/src/renderer/shared_frame.rs";
        receipt["files"][file]["functions"] = json!(19);
        let after = receipt.to_string().into_bytes();
        let beside = |place: &str| match place {
            "sf-after.json" => Ok(after.clone()),
            other => receipts(other),
        };
        let value = step(|_| {});
        let entry = stated("step.json", STEP.as_bytes(), &value, &beside).unwrap();
        let drawn = &entry.run["report"]["graph"]["after"]["files"][0]["functions"];
        let drawn = drawn.as_array().unwrap();
        assert_eq!(drawn.len(), 19);
        assert_eq!(
            drawn[17..],
            [json!("(not named 18)"), json!("(not named 19)")]
        );
    }

    fn entry_with(model: Value) -> Entry {
        entry(&step(|v| v["model"] = model)).unwrap()
    }

    #[test]
    fn a_model_part_is_carried_with_or_without_the_endpoint_check() {
        let compared = json!([{"measure": "first-reply acceptance", "reference": 0.8, "now": 0.82, "tolerance": 0.05}]);
        let checked = entry_with(json!({"check": {"verdict": ENDPOINT[0], "compared": compared}}));
        let check = checked.model.unwrap().check.unwrap();
        assert_eq!(
            (check.verdict.as_str(), check.compared.len()),
            (ENDPOINT[0], 1)
        );
        let unchecked = entry_with(json!({"check": null}));
        assert_eq!(unchecked.model, Some(ModelUse { check: None }));
        assert_eq!(entry_without_receipts().model, None);
        let why = why(|v| v["model"] = json!({"check": {"verdict": "fine", "compared": []}}));
        assert_eq!(
            why,
            "step.json: model.check.verdict: \"fine\" is not a verdict of the endpoint check"
        );
    }

    #[test]
    fn the_branch_and_uncommitted_changes_are_the_code() {
        let entry = entry(&step(|v| {
            v["branch"] = json!("lesscode/shared-frame");
            v["uncommitted"] = json!(true);
        }))
        .unwrap();
        assert_eq!(entry.code.branch.as_deref(), Some("lesscode/shared-frame"));
        assert_eq!(
            (entry.code.uncommitted, entry.code.repository),
            (Some(true), None)
        );
        assert_eq!(
            entry.run["subject"]["branch"],
            json!("lesscode/shared-frame")
        );
    }

    #[test]
    fn a_part_the_format_does_not_know_is_refused_with_the_file_and_the_part() {
        let top = why(|v| v["colour"] = json!("red"));
        assert!(
            top.starts_with("step.json: unknown field `colour`"),
            "{top}"
        );
        let row = why(|v| v["metrics"][1]["colour"] = json!("red"));
        assert!(
            row.starts_with("step.json: unknown field `colour`"),
            "{row}"
        );
        let schema = why(|v| v["schema"] = json!(2));
        assert_eq!(
            schema,
            "step.json: schema: 2 is not a format version of the step file"
        );
        assert_eq!(
            why(|v| v["title"] = json!(" ")),
            "step.json: title: the part is empty"
        );
        let shapes = why(|v| v["shapes"][0]["side"] = json!("middle"));
        assert!(
            shapes.starts_with(
                "step.json: shapes[0]: shapes of SharedFrame: side is before or after"
            ),
            "{shapes}"
        );
    }

    #[test]
    fn an_unknown_term_or_a_metric_of_another_dimension_is_refused_with_the_file_and_the_term() {
        let unknown = why(|v| v["metrics"][4]["metric"] = json!("branch-count"));
        assert_eq!(
            unknown,
            "step.json: metrics[4]: branch-count: the vocabulary has no term of this id"
        );
        let other = why(|v| v["metrics"][1]["dimension"] = json!("size"));
        let under = "step.json: metrics[1]: representable-states: the metric is under the dimension mutable-state";
        assert!(other.starts_with(under), "{other}");
        let both = why(|v| v["metrics"][1]["custom"] = json!({"label": "x", "definition": "y"}));
        assert_eq!(
            both,
            "step.json: metrics[1]: the row has both a metric and a custom metric"
        );
    }

    #[test]
    fn the_receipts_come_in_pairs_and_give_the_rows_of_the_call_graph() {
        let one = why(|v| drop(v.as_object_mut().unwrap().remove("scope_after")));
        assert_eq!(
            one,
            "step.json: it names one receipt of the scope measure; the drawing takes both"
        );
        let call_edges = json!({"metric": "call-edges", "before": 1, "after": 1});
        let rows = why(|v| v["metrics"].as_array_mut().unwrap().push(call_edges));
        assert!(
            rows.starts_with("step.json: it states rows of the call graph and names receipts"),
            "{rows}"
        );
        let missing = why(|v| v["scope_before"] = json!("gone.json"));
        assert_eq!(
            missing,
            "step.json: scope_before: gone.json: no file gone.json"
        );
        let beside = |place: &str| match place {
            "sf-before.json" => Ok(b"{}".to_vec()),
            other => receipts(other),
        };
        let value = step(|_| {});
        let bad = stated("step.json", STEP.as_bytes(), &value, &beside)
            .unwrap_err()
            .to_string();
        assert!(
            bad.starts_with("step.json: scope_before: it is no receipt of measure-scope"),
            "{bad}"
        );
    }

    #[test]
    fn a_page_and_a_step_file_are_read_in_the_order_named() {
        let label = json!({"about": "check.html", "project": "drift-rdp", "title": "Display path, 6 files"});
        let notes = json!({"schema": 1, "kind": NOTES_KIND, "labels": [label]});
        let named = |name: &str, bytes: Vec<u8>| Named {
            name: name.to_owned(),
            bytes,
        };
        let inputs = [
            named("step-shared-frame.json", STEP.as_bytes().to_vec()),
            named("notes.json", notes.to_string().into_bytes()),
            named("check.html", CHECK.to_vec()),
        ];
        let beside = |input: &Named, place: &str| {
            assert_eq!(input.name, "step-shared-frame.json");
            receipts(place)
        };
        let (entries, notes) = read(&inputs, &beside).unwrap();
        let kinds: Vec<_> = entries
            .iter()
            .map(|e| (e.input.kind, e.title.as_str()))
            .collect();
        let want = vec![
            (InputKind::StepFile, "SharedFrame, one type"),
            (InputKind::Report, "Display path, 6 files"),
        ];
        assert_eq!(kinds, want);
        assert_eq!(entries[0].input.sha256, sha256_hex(STEP.as_bytes()));
        assert!(notes.is_some());
    }
}
