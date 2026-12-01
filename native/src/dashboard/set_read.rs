//! Reading a report set: the one reader, which takes a set strictly and names the part it refuses,
//! and the checks of its steps and rows against the vocabulary the set carries.
//!
//! Governed by `.kiro/specs/report-set/design.md` (`dashboard::set`, "Implementation Notes", as
//! amended 2026-11-27). Split from `set.rs` under the file budget; the types and the format stay there.

use serde::de::DeserializeOwned;
use serde_json::{Map, Value};

use super::set::{MetricRow, Refused, ReportSet, Step, DIMENSIONS, ENDPOINT, FORMAT, KIND};
use super::snapshot;

fn refuse<T>(part: impl Into<String>, why: impl Into<String>) -> Result<T, Refused> {
    Err(Refused::Part {
        part: part.into(),
        why: why.into(),
    })
}

const HEAD: [&str; 10] = [
    "schema",
    "kind",
    "tool",
    "as_of",
    "author",
    "vocabulary",
    "inputs",
    "projects",
    "notes",
    "steps",
];
const HEAD_REQUIRED: [&str; 8] = [
    "schema",
    "kind",
    "tool",
    "vocabulary",
    "inputs",
    "projects",
    "notes",
    "steps",
];
const STEP: [&str; 10] = [
    "id",
    "project",
    "title",
    "judged",
    "outcome_from",
    "notes",
    "code",
    "metrics",
    "model",
    "run",
];
const STEP_REQUIRED: [&str; 8] = [
    "id", "project", "title", "judged", "notes", "code", "metrics", "run",
];

/// A record with only the parts the format knows, and every required one.
fn record<'a>(
    value: &'a Value,
    at: &str,
    known: &[&str],
    required: &[&str],
) -> Result<&'a Map<String, Value>, Refused> {
    let Some(map) = value.as_object() else {
        return refuse(at, "it is not a record");
    };
    let within = |key: &str| {
        if at.is_empty() {
            key.to_owned()
        } else {
            format!("{at}.{key}")
        }
    };
    if let Some(key) = map.keys().find(|k| !known.contains(&k.as_str())) {
        return refuse(within(key), "the format does not know this part");
    }
    match required.iter().find(|k| !map.contains_key(**k)) {
        Some(key) => refuse(within(key), "the part is missing"),
        None => Ok(map),
    }
}

/// One part, read as its type; an absent optional part is `None`.
fn field<T: DeserializeOwned>(map: &Map<String, Value>, at: &str, key: &str) -> Result<T, Refused> {
    let part = if at.is_empty() {
        key.to_owned()
    } else {
        format!("{at}.{key}")
    };
    let value = map.get(key).cloned().unwrap_or(Value::Null);
    serde_json::from_value(value).or_else(|e| refuse(part, e.to_string()))
}

/// A list part, each entry read as its type and named by its place.
fn list<T: DeserializeOwned>(
    map: &Map<String, Value>,
    at: &str,
    key: &str,
) -> Result<Vec<T>, Refused> {
    let part = if at.is_empty() {
        key.to_owned()
    } else {
        format!("{at}.{key}")
    };
    let Some(items) = map.get(key).and_then(Value::as_array) else {
        return refuse(part, "it is not a list");
    };
    let entry = |(i, v): (usize, &Value)| {
        serde_json::from_value(v.clone()).or_else(|e| refuse(format!("{part}[{i}]"), e.to_string()))
    };
    items.iter().enumerate().map(entry).collect()
}

fn format_version(map: &Map<String, Value>) -> Result<u32, Refused> {
    let Some(schema) = map.get("schema") else {
        return refuse("schema", "the set states no format version");
    };
    match schema.as_u64() {
        Some(n) if n > u64::from(FORMAT) => refuse(
            "schema",
            format!("the set was written in format {n}, and this tool reads format {FORMAT}"),
        ),
        Some(n) if n == u64::from(FORMAT) => Ok(FORMAT),
        _ => refuse(
            "schema",
            format!("{schema} is not a format version of the set"),
        ),
    }
}

/// A run of the format the tool writes: a record with its format version, its command and whether
/// it ended.
fn run(value: &Value, at: &str) -> Result<Value, Refused> {
    let is_run = value.get("schema").and_then(Value::as_u64) == Some(u64::from(snapshot::SCHEMA))
        && value.get("command").is_some_and(Value::is_string)
        && value.get("ended").is_some_and(Value::is_boolean);
    if is_run {
        Ok(value.clone())
    } else {
        refuse(
            at,
            format!("it is not a run of format {}", snapshot::SCHEMA),
        )
    }
}

fn step(value: &Value, at: &str) -> Result<Step, Refused> {
    let map = record(value, at, &STEP, &STEP_REQUIRED)?;
    Ok(Step {
        id: field(map, at, "id")?,
        project: field(map, at, "project")?,
        title: field(map, at, "title")?,
        judged: field(map, at, "judged")?,
        outcome_from: field(map, at, "outcome_from")?,
        notes: list(map, at, "notes")?,
        code: field(map, at, "code")?,
        metrics: list(map, at, "metrics")?,
        model: field(map, at, "model")?,
        run: run(&map["run"], &format!("{at}.run"))?,
    })
}

/// Reads a set and checks it. A refusal names the part.
pub fn read(text: &str) -> Result<ReportSet, Refused> {
    let value: Value =
        serde_json::from_str(text).or_else(|e| refuse("the file", format!("not JSON: {e}")))?;
    let Some(head) = value.as_object() else {
        return refuse("the file", "it holds no record at its top");
    };
    let schema = format_version(head)?;
    if head.get("kind").and_then(Value::as_str) != Some(KIND) {
        return refuse("kind", format!("the file does not say that it is a {KIND}"));
    }
    let head = record(&value, "", &HEAD, &HEAD_REQUIRED)?;
    let Some(steps) = head["steps"].as_array() else {
        return refuse("steps", "it is not a list");
    };
    let steps = steps
        .iter()
        .enumerate()
        .map(|(i, s)| step(s, &format!("steps[{i}]")));
    let set = ReportSet {
        schema,
        kind: KIND.to_owned(),
        tool: field(head, "", "tool")?,
        as_of: field(head, "", "as_of")?,
        author: field(head, "", "author")?,
        vocabulary: field(head, "", "vocabulary")?,
        inputs: list(head, "", "inputs")?,
        projects: list(head, "", "projects")?,
        notes: list(head, "", "notes")?,
        steps: steps.collect::<Result<_, _>>()?,
    };
    check(&set)?;
    Ok(set)
}

/// Whether `word` is a value of the carried term `term`, and if not, why.
fn value_of(set: &ReportSet, term: &str, word: &str) -> Result<(), String> {
    match set.vocabulary.terms.get(term) {
        None => Err(format!(
            "the set's vocabulary does not hold the term {term}"
        )),
        Some(t) if t.values.iter().any(|v| v == word) => Ok(()),
        Some(_) => Err(format!("{word:?} is not a value of {term}")),
    }
}

fn check_row(set: &ReportSet, row: &MetricRow) -> Result<(), String> {
    let terms = &set.vocabulary.terms;
    if !terms.contains_key(&row.dimension) {
        return Err(format!(
            "the set's vocabulary does not hold the term {}",
            row.dimension
        ));
    }
    if !DIMENSIONS.contains(&row.dimension.as_str()) {
        return Err(format!(
            "{} is not a dimension of the three groups",
            row.dimension
        ));
    }
    match (&row.metric, &row.custom) {
        (Some(_), Some(_)) => {
            return Err("the row has both a metric and a custom metric".to_owned())
        }
        (None, None) if row.result != "not measured" => {
            return Err("the row has neither a metric nor a custom metric".to_owned())
        }
        (None, Some(c)) if c.definition.trim().is_empty() => {
            return Err(format!("the custom metric {:?} has no definition", c.label))
        }
        _ => {}
    }
    if let Some(metric) = &row.metric {
        match terms.get(metric) {
            None => {
                return Err(format!(
                    "the set's vocabulary does not hold the term {metric}"
                ))
            }
            Some(t) if !t.broader.contains(&row.dimension) => {
                return Err(format!("{metric} is not a metric of {}", row.dimension))
            }
            Some(_) => {}
        }
    }
    value_of(set, "metric-result", &row.result)?;
    for (term, word) in [
        ("expected-change", &row.expected),
        ("evidence-source", &row.evidence),
    ] {
        word.as_deref().map_or(Ok(()), |w| value_of(set, term, w))?;
    }
    for word in [&row.before, &row.after]
        .into_iter()
        .flatten()
        .filter_map(Value::as_str)
    {
        let Some(metric) = &row.metric else {
            return Err(format!("{word:?} stands where a custom metric has numbers"));
        };
        value_of(set, metric, word)?;
    }
    Ok(())
}

fn check_step(set: &ReportSet, step: &Step, at: &str) -> Result<(), Refused> {
    if !set.projects.iter().any(|p| p.id == step.project) {
        return refuse(
            format!("{at}.project"),
            format!("{} names no project of the set", step.project),
        );
    }
    if step.code.withheld && (step.code.repository.is_some() || step.code.branch.is_some()) {
        return refuse(
            format!("{at}.code"),
            "the code is marked withheld and still holds a repository or a branch",
        );
    }
    for (j, row) in step.metrics.iter().enumerate() {
        let part = format!("{at}.metrics[{j}]");
        check_row(set, row).or_else(|why| refuse(part, why))?;
    }
    if let Some(missing) = DIMENSIONS
        .iter()
        .find(|d| !step.metrics.iter().any(|r| r.dimension == **d))
    {
        return refuse(
            format!("{at}.metrics"),
            format!("no row for the dimension {missing}"),
        );
    }
    match step.model.as_ref().and_then(|m| m.check.as_ref()) {
        Some(c) if !ENDPOINT.contains(&c.verdict.as_str()) => refuse(
            format!("{at}.model.check.verdict"),
            format!("{:?} is not a verdict the format knows", c.verdict),
        ),
        _ => Ok(()),
    }
}

/// The rules a set keeps beyond its types: steps name projects of the set, numbers are unique, and
/// every row is named by the set's vocabulary.
pub fn check(set: &ReportSet) -> Result<(), Refused> {
    for (k, p) in set.projects.iter().enumerate() {
        if set.projects[..k].iter().any(|q| q.id == p.id) {
            return refuse(
                format!("projects[{k}].id"),
                format!("{} names a second project", p.id),
            );
        }
    }
    for (i, s) in set.steps.iter().enumerate() {
        let at = format!("steps[{i}]");
        if let Some(j) = set.steps[..i].iter().position(|t| t.id == s.id) {
            return refuse(
                format!("{at}.id"),
                format!("{} is also the number of steps[{j}]", s.id),
            );
        }
        check_step(set, s, &at)?;
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::super::set::{write, GROUPS};
    use super::super::vocabulary::Term;
    use super::*;
    use serde_json::json;

    /// The fixed sets of task 2.1, which the page's checks show.
    const FIXED: [(&str, &str); 4] = [
        ("set-six", include_str!("../../page/set-six.json")),
        ("set-project", include_str!("../../page/set-project.json")),
        ("set-run", include_str!("../../page/set-run.json")),
        ("set-model", include_str!("../../page/set-model.json")),
    ];

    fn part_of(result: Result<ReportSet, Refused>) -> (String, String) {
        match result {
            Ok(_) => panic!("the set was taken"),
            Err(Refused::Part { part, why }) => (part, why),
        }
    }

    /// The refusal of the one-step fixed set after `change`.
    fn refused(change: impl FnOnce(&mut Value)) -> (String, String) {
        let mut value: Value = serde_json::from_str(FIXED[2].1).unwrap();
        change(&mut value);
        part_of(read(&value.to_string()))
    }

    fn row(value: &mut Value, j: usize) -> &mut Value {
        &mut value["steps"][0]["metrics"][j]
    }

    #[test]
    fn the_fixed_sets_are_read_unchanged_and_written_again_as_the_same_set() {
        for (name, text) in FIXED {
            let set = read(text).unwrap_or_else(|r| panic!("{name}: {r}"));
            let written = write(&set).unwrap();
            let again = read(&written).unwrap_or_else(|r| panic!("{name} written: {r}"));
            assert_eq!(again, set, "{name}");
            assert_eq!(write(&again).unwrap(), written, "{name}: the same bytes");
        }
    }

    #[test]
    fn the_format_version_is_refused_when_newer_missing_or_not_a_number() {
        let (part, why) = refused(|v| v["schema"] = json!(2));
        assert_eq!(part, "schema");
        assert!(why.contains("format 2"), "{why}");
        let (part, why) = refused(|v| {
            v.as_object_mut().unwrap().remove("schema");
        });
        assert_eq!(
            (part.as_str(), why.as_str()),
            ("schema", "the set states no format version")
        );
        assert_eq!(refused(|v| v["schema"] = json!("1")).0, "schema");
        assert_eq!(refused(|v| v["kind"] = json!("lesscode run")).0, "kind");
    }

    #[test]
    fn a_missing_or_unknown_part_of_the_head_is_named() {
        for key in ["tool", "vocabulary", "inputs", "projects", "notes", "steps"] {
            let (part, why) = refused(|v| {
                v.as_object_mut().unwrap().remove(key);
            });
            assert_eq!((part.as_str(), why.as_str()), (key, "the part is missing"));
        }
        let (part, why) = refused(|v| v["overall"] = json!("improved"));
        assert_eq!(
            (part.as_str(), why.as_str()),
            ("overall", "the format does not know this part")
        );
        assert_eq!(refused(|v| v["tool"]["build"] = json!("x")).0, "tool");
        assert_eq!(
            refused(|v| v["inputs"][0]["size"] = json!(1)).0,
            "inputs[0]"
        );
        assert_eq!(
            refused(|v| v["vocabulary"]["terms"]["verdict"]["min"] = json!(0)).0,
            "vocabulary"
        );
    }

    #[test]
    fn a_step_is_refused_with_its_part() {
        assert_eq!(
            refused(|v| v["steps"][0]["lens"] = json!([])).0,
            "steps[0].lens"
        );
        let (part, why) = refused(|v| {
            v["steps"][0].as_object_mut().unwrap().remove("code");
        });
        assert_eq!(
            (part.as_str(), why.as_str()),
            ("steps[0].code", "the part is missing")
        );
        assert_eq!(
            refused(|v| v["steps"][0]["run"] = json!({"schema": 1})).0,
            "steps[0].run"
        );
        assert_eq!(
            refused(|v| v["steps"][0]["run"]["schema"] = json!(2)).0,
            "steps[0].run"
        );
        assert_eq!(
            refused(|v| v["steps"][0]["run"] = json!("a run")).0,
            "steps[0].run"
        );
        let (part, why) = refused(|v| v["steps"][0]["project"] = json!("p9"));
        assert_eq!(part, "steps[0].project");
        assert!(why.contains("p9"), "{why}");
        let (part, why) = refused(|v| {
            let first = v["steps"][0].clone();
            v["steps"].as_array_mut().unwrap().push(first);
        });
        assert_eq!(part, "steps[1].id");
        assert!(why.contains("steps[0]"), "{why}");
    }

    #[test]
    fn a_step_without_a_row_for_each_dimension_is_refused() {
        let (part, why) = refused(|v| {
            let rows = v["steps"][0]["metrics"].as_array_mut().unwrap();
            rows.retain(|r| r["dimension"] != "call-graph");
        });
        assert_eq!(
            (part.as_str(), why.as_str()),
            ("steps[0].metrics", "no row for the dimension call-graph")
        );
    }

    #[test]
    fn a_row_is_refused_for_its_terms_and_its_two_kinds_of_metric() {
        let (part, why) = refused(|v| row(v, 0)["metric"] = json!("line-count"));
        assert_eq!(part, "steps[0].metrics[0]");
        assert!(why.contains("does not hold the term line-count"), "{why}");
        let (_, why) = refused(|v| row(v, 0)["dimension"] = json!("readability"));
        assert!(why.contains("does not hold the term readability"), "{why}");
        let (_, why) = refused(|v| row(v, 0)["metric"] = json!("call-edges"));
        assert!(why.contains("not a metric of size"), "{why}");
        let custom = json!({"label": "cells", "definition": "Fields counted by hand."});
        let (_, why) = refused(|v| row(v, 0)["custom"] = custom.clone());
        assert!(why.contains("both"), "{why}");
        let (_, why) = refused(|v| row(v, 0)["metric"] = Value::Null);
        assert!(why.contains("neither"), "{why}");
        let (_, why) = refused(|v| row(v, 0)["result"] = json!("better"));
        assert!(why.contains("not a value of metric-result"), "{why}");
        let (_, why) = refused(|v| row(v, 0)["evidence"] = json!("guessed"));
        assert!(why.contains("not a value of evidence-source"), "{why}");
        assert_eq!(
            refused(|v| row(v, 0)["moved"] = json!(true)).0,
            "steps[0].metrics[0]"
        );
    }

    #[test]
    fn withheld_code_with_a_repository_and_an_unknown_endpoint_verdict_are_refused() {
        let (part, why) = refused(|v| v["steps"][0]["code"]["withheld"] = json!(true));
        assert_eq!(part, "steps[0].code");
        assert!(why.contains("withheld"), "{why}");
        let check = json!({"check": {"verdict": "endpoint fine", "compared": []}});
        let (part, why) = refused(|v| v["steps"][0]["model"] = check);
        assert_eq!(part, "steps[0].model.check.verdict");
        assert!(why.contains("endpoint fine"), "{why}");
        let known = json!({"check": {"verdict": ENDPOINT[0], "compared": []}});
        let mut value: Value = serde_json::from_str(FIXED[2].1).unwrap();
        value["steps"][0]["model"] = known;
        read(&value.to_string()).unwrap();
    }

    #[test]
    fn the_groups_and_dimensions_are_those_of_the_vocabulary_and_the_page() {
        let vocabulary = super::super::vocabulary::bundled().unwrap();
        let in_group = |t: &Term| t.broader.iter().any(|b| GROUPS.contains(&b.as_str()));
        let mut dimensions: Vec<&str> = vocabulary
            .terms()
            .iter()
            .filter(|(_, t)| in_group(t))
            .map(|(id, _)| id.as_str())
            .collect();
        dimensions.sort_by_key(|id| DIMENSIONS.iter().position(|d| d == id));
        assert_eq!(dimensions, DIMENSIONS);
        let page = include_str!("../../page/run.html");
        let quoted = |ids: &[&str]| {
            ids.iter()
                .map(|d| format!("'{d}'"))
                .collect::<Vec<_>>()
                .join(", ")
        };
        assert!(page.contains(&format!("var GROUPS = [{}];", quoted(&GROUPS))));
        assert!(page.contains(&format!("var DIMENSIONS = [{}];", quoted(&DIMENSIONS))));
        assert!(page.contains(&format!("var ENDPOINT = [{}];", quoted(&ENDPOINT))));
        assert!(page.contains(&format!("var SET_FORMAT = {FORMAT};")));
        // The page refuses the parts the reader does not know, with the same lists (task 2.5).
        assert!(page.contains(&format!("var HEAD = [{}];", quoted(&HEAD))));
        assert!(page.contains(&format!("var STEP = [{}];", quoted(&STEP))));
    }
}
