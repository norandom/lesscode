//! A run's lens rows, and the rows of a step file, as metric rows in the terms of the vocabulary.
//!
//! Governed by `.kiro/specs/report-set/design.md` (`dashboard::vocabulary`, `map_row` and
//! `stated_rows`, as amended 2026-11-27) and tasks 4.1 and 4.2. This is the prototype's mapping, which the owner accepted in R202. It
//! stands beside `vocabulary.rs`, not inside it, so that each file stays under its ceiling. A row is
//! read as any version of the page wrote it: parts a version did not write are absent.

use serde::Deserialize;
use serde_json::Value;

use super::set::{Custom, MetricRow, Refused, DIMENSIONS};
use super::vocabulary::{normal, Vocabulary};

/// The wordings of an expected change the tool has written, and the value of `expected-change`
/// each one is.
const EXPECTED: [(&str, &str); 5] = [
    ("falls", "decrease"),
    ("stays", "no change"),
    ("does not rise", "no increase"),
    (
        "unnoticed faults do not rise in any function",
        "no increase",
    ),
    (
        "no routine above its limit gets worse",
        "no increase above limit",
    ),
];

/// Words the tool has written for a value of a metric, and the value.
const VALUES: [(&str, &str); 1] = [("do not pass", "fail")];

/// The tool's one row "noticed; unnoticed; neither" as three metrics, in that order.
const MUTANTS: [&str; 3] = ["mutants-killed", "mutants-survived", "mutants-not-judged"];
/// Which of the three the check judges; the two others are shown beside it.
const JUDGED: usize = 1;

/// A lens row as a report page holds it.
#[derive(Debug, Default, Deserialize)]
#[serde(default)]
struct Row {
    lens: String,
    measure: String,
    metric: Option<String>,
    before: Option<Value>,
    after: Option<Value>,
    expected: String,
    moved: Option<bool>,
    measured: bool,
    command: Option<String>,
    handed_in: bool,
}

fn refuse<T>(part: impl Into<String>, why: impl Into<String>) -> Result<T, Refused> {
    Err(Refused::Part {
        part: part.into(),
        why: why.into(),
    })
}

/// The value of `expected-change` that a wording is; `None` where the row states no direction.
fn expected(v: &Vocabulary, wording: &str, at: &str) -> Result<Option<String>, Refused> {
    if wording.trim().is_empty() {
        return Ok(None);
    }
    let values = v.term("expected-change").map(|t| t.values.as_slice());
    if values
        .unwrap_or_default()
        .iter()
        .any(|value| value == wording)
    {
        return Ok(Some(wording.to_owned()));
    }
    match EXPECTED.iter().find(|(written, _)| *written == wording) {
        Some((_, value)) => Ok(Some((*value).to_owned())),
        None => refuse(
            at,
            format!("the expected change {wording:?} is no value of expected-change and no wording the tool has written"),
        ),
    }
}

/// The value of `metric-result` that `moved` is, for values that were measured or stated.
fn judged(moved: Option<bool>, before: &Option<Value>, after: &Option<Value>) -> &'static str {
    match moved {
        Some(true) => "as expected",
        Some(false) if before == after => "unchanged",
        Some(false) => "not as expected",
        None => "not judged",
    }
}

/// The value of `metric-result` of a lens row.
fn result(row: &Row) -> &'static str {
    match row.measured {
        true => judged(row.moved, &row.before, &row.after),
        false => "not measured",
    }
}

/// A value as the vocabulary has it: a number as it is, a word the tool has written as the value
/// of the metric's term.
fn worded(value: Option<Value>) -> Option<Value> {
    let Some(Value::String(word)) = &value else {
        return value;
    };
    let known = VALUES.iter().find(|(written, _)| written == word);
    known.map_or(value.clone(), |(_, term)| Some(Value::from(*term)))
}

/// The three counts of the tool's row of planted faults.
fn three(value: &Option<Value>) -> Option<[u64; 3]> {
    let counts = value.as_ref()?.as_str()?.split(';');
    let counts: Option<Vec<u64>> = counts.map(|n| n.trim().parse().ok()).collect();
    counts?.try_into().ok()
}

fn mutants(row: &MetricRow, before: [u64; 3], after: [u64; 3]) -> Vec<MetricRow> {
    let one = |(i, id): (usize, &&str)| {
        let result = match (i == JUDGED, before[i] == after[i]) {
            (true, _) => row.result.clone(),
            (false, true) => "unchanged".to_owned(),
            (false, false) => "not judged".to_owned(),
        };
        MetricRow {
            metric: Some((*id).to_owned()),
            before: Some(before[i].into()),
            after: Some(after[i].into()),
            expected: row.expected.clone().filter(|_| i == JUDGED),
            result,
            ..row.clone()
        }
    };
    MUTANTS.iter().enumerate().map(one).collect()
}

/// The metric of a row: the one its id names, or the one its wording names; `None` where the
/// wording names no metric of the row's dimension.
fn metric(v: &Vocabulary, row: &Row, dimension: &str, at: &str) -> Result<Option<String>, Refused> {
    match &row.metric {
        Some(id) if v.under(id, dimension) => Ok(Some(id.clone())),
        Some(id) => refuse(
            format!("{at}: {id}"),
            format!("the vocabulary has no metric {id} in the dimension {dimension}"),
        ),
        None => {
            let named = v.named(&row.measure).filter(|id| v.under(id, dimension));
            Ok(named.map(str::to_owned))
        }
    }
}

/// A wording that names no metric, with its definition from the notes file.
fn custom(row: &Row, defined: &[Custom], at: &str) -> Result<Custom, Refused> {
    let wording = normal(&row.measure);
    match defined.iter().find(|c| normal(&c.label) == wording) {
        Some(c) => Ok(Custom {
            label: row.measure.clone(),
            definition: c.definition.clone(),
        }),
        None => refuse(
            format!("{at}: {:?}", row.measure),
            "the wording names no metric of the vocabulary, and the notes file gives it no definition under custom",
        ),
    }
}

/// The metric rows of one lens row of a run. `at` names the input and the row; `defined` are the
/// definitions of custom metrics in the notes file.
pub fn map_row(
    v: &Vocabulary,
    lens: &Value,
    at: &str,
    defined: &[Custom],
) -> Result<Vec<MetricRow>, Refused> {
    let row =
        Row::deserialize(lens).or_else(|e| refuse(at, format!("the row cannot be read: {e}")))?;
    let at = format!("{at}, lens {:?}", row.lens);
    let dimension = v.named(&row.lens).filter(|d| DIMENSIONS.contains(d));
    let Some(dimension) = dimension else {
        return refuse(at, "the vocabulary has no dimension of this name");
    };
    let source = if row.handed_in {
        "reported"
    } else {
        "measured"
    };
    let measured = row.measured.then_some(source);
    let base = MetricRow {
        dimension: dimension.to_owned(),
        metric: None,
        custom: None,
        detail: None,
        before: None,
        after: None,
        expected: expected(v, &row.expected, &at)?,
        result: result(&row).to_owned(),
        evidence: measured.map(str::to_owned),
        source: row.command.clone().filter(|_| row.measured),
    };
    if !row.measured {
        return Ok(vec![base]);
    }
    if let (true, Some(b), Some(a)) = (
        dimension == "test-strength",
        three(&row.before),
        three(&row.after),
    ) {
        return Ok(mutants(&base, b, a));
    }
    let (metric, custom) = match metric(v, &row, dimension, &at)? {
        Some(id) => (Some(id), None),
        None => (None, Some(custom(&row, defined, &at)?)),
    };
    Ok(vec![MetricRow {
        metric,
        custom,
        before: worded(row.before),
        after: worded(row.after),
        ..base
    }])
}

/// A row of a step file: a metric named by its term id, or a custom metric with its dimension.
#[derive(Debug, Clone, PartialEq, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct StatedMetric {
    pub metric: Option<String>,
    pub custom: Option<Custom>,
    /// Required for a custom metric; for a metric, its parent, which may be left out.
    pub dimension: Option<String>,
    pub detail: Option<String>,
    pub before: Option<Value>,
    pub after: Option<Value>,
    pub expected: Option<String>,
    /// Whether it moved as expected, where the numbers cannot say.
    pub moved: Option<bool>,
    /// Where the numbers are from.
    pub command: Option<String>,
}

/// The dimension of a stated row: the parent of its metric, or the one stated for its custom
/// metric.
fn dimension_of(v: &Vocabulary, row: &StatedMetric, at: &str) -> Result<String, Refused> {
    match (&row.metric, &row.custom) {
        (Some(_), Some(_)) => refuse(at, "the row has both a metric and a custom metric"),
        (None, None) => refuse(at, "the row has neither a metric nor a custom metric"),
        (Some(id), None) => {
            let Some(term) = v.term(id) else {
                return refuse(
                    format!("{at}: {id}"),
                    "the vocabulary has no term of this id",
                );
            };
            let parent = term
                .broader
                .iter()
                .find(|b| DIMENSIONS.contains(&b.as_str()));
            let Some(parent) = parent else {
                return refuse(
                    format!("{at}: {id}"),
                    "the term is no metric of a dimension",
                );
            };
            match &row.dimension {
                Some(stated) if stated != parent => refuse(
                    format!("{at}: {id}"),
                    format!("the metric is under the dimension {parent}, not under {stated}"),
                ),
                _ => Ok(parent.clone()),
            }
        }
        (None, Some(custom)) => {
            let Some(dimension) = &row.dimension else {
                return refuse(at, "a custom metric states its dimension");
            };
            if !DIMENSIONS.contains(&dimension.as_str()) {
                return refuse(
                    format!("{at}: {dimension}"),
                    "the vocabulary has no dimension of this id",
                );
            }
            if custom.label.trim().is_empty() || custom.definition.trim().is_empty() {
                return refuse(at, "a custom metric states its label and its definition");
            }
            Ok(dimension.clone())
        }
    }
}

/// A stated value is a number, or for a metric a value of its term.
fn value_of(
    v: &Vocabulary,
    row: &StatedMetric,
    value: &Option<Value>,
    at: &str,
) -> Result<(), Refused> {
    match (value, &row.metric) {
        (None, _) | (Some(Value::Number(_)), _) => Ok(()),
        (Some(Value::String(word)), Some(id)) => {
            let values = v.term(id).map(|t| t.values.as_slice()).unwrap_or_default();
            match values.contains(word) {
                true => Ok(()),
                false => refuse(
                    format!("{at}: {id}"),
                    format!("{word:?} is not a value of the metric"),
                ),
            }
        }
        (Some(Value::String(word)), None) => refuse(
            at,
            format!("{word:?} stands where a custom metric has a number"),
        ),
        (Some(other), _) => refuse(
            at,
            format!("{other} is neither a number nor a value of the metric"),
        ),
    }
}

/// Whether the stated values moved the way the expected change says; where the numbers cannot say,
/// as the file states it.
fn moved(row: &StatedMetric, expected: Option<&str>) -> Option<bool> {
    let number = |v: &Option<Value>| v.as_ref().and_then(Value::as_f64);
    match (expected, number(&row.before).zip(number(&row.after))) {
        (Some("decrease"), Some((before, after))) => Some(after < before),
        (Some("no increase"), Some((before, after))) => Some(after <= before),
        (Some("no change"), _) => Some(row.before == row.after),
        _ => row.moved,
    }
}

/// The metric rows of a step file. Every row is marked as reported. `at` names the file.
pub fn stated_rows(
    v: &Vocabulary,
    metrics: &[StatedMetric],
    at: &str,
) -> Result<Vec<MetricRow>, Refused> {
    let mut rows = Vec::new();
    for (k, row) in metrics.iter().enumerate() {
        let at = format!("{at}: metrics[{k}]");
        let dimension = dimension_of(v, row, &at)?;
        value_of(v, row, &row.before, &at)?;
        value_of(v, row, &row.after, &at)?;
        let expected = expected(v, row.expected.as_deref().unwrap_or_default(), &at)?;
        let moved = moved(row, expected.as_deref());
        rows.push(MetricRow {
            dimension,
            metric: row.metric.clone(),
            custom: row.custom.clone(),
            detail: row.detail.clone(),
            before: row.before.clone(),
            after: row.after.clone(),
            result: judged(moved, &row.before, &row.after).to_owned(),
            expected,
            evidence: Some("reported".to_owned()),
            source: row.command.clone(),
        });
    }
    Ok(rows)
}

#[cfg(test)]
mod tests {
    use super::super::vocabulary::bundled;
    use super::*;
    use serde_json::json;

    fn rows(lens: Value) -> Result<Vec<MetricRow>, Refused> {
        map_row(bundled().unwrap(), &lens, "page.html", &[])
    }

    fn one(lens: Value) -> MetricRow {
        let mut rows = rows(lens).unwrap();
        assert_eq!(rows.len(), 1);
        rows.remove(0)
    }

    fn why(lens: Value, defined: &[Custom]) -> String {
        let refused = map_row(bundled().unwrap(), &lens, "page.html", defined).unwrap_err();
        refused.to_string()
    }

    /// Every wording `step check` writes, as `check_report` writes it.
    #[test]
    fn every_wording_of_step_check_names_a_term() {
        let written = [
            (
                "Size",
                "tokens of the files in scope",
                "size",
                "token-count",
            ),
            (
                "Size",
                "syntax nodes of the files in scope",
                "size",
                "ast-node-count",
            ),
            ("Structure", "functions", "call-graph", "function-count"),
            (
                "Structure",
                "calls from one function to another",
                "call-graph",
                "call-edges",
            ),
            (
                "Structure",
                "pairs of files with a call between them",
                "call-graph",
                "coupled-file-pairs",
            ),
            (
                "Behaviour kept",
                "your tests on the code, with no fault planted",
                "behaviour-preservation",
                "test-result",
            ),
        ];
        for (lens, measure, dimension, metric) in written {
            let row = one(
                json!({"lens": lens, "measure": measure, "before": 2, "after": 1,
                "expected": "falls", "moved": true, "measured": true, "command": "c"}),
            );
            assert_eq!(
                (row.dimension.as_str(), row.metric.as_deref()),
                (dimension, Some(metric))
            );
            assert_eq!(
                (row.evidence.as_deref(), row.source.as_deref()),
                (Some("measured"), Some("c"))
            );
        }
        for (lens, dimension) in [
            ("State", "mutable-state"),
            ("Local complexity", "function-complexity"),
            ("Protection", "test-strength"),
            ("Structure", "call-graph"),
        ] {
            let row = one(
                json!({"lens": lens, "measure": "anything", "expected": "falls",
                "measured": false, "note": "not measured here"}),
            );
            assert_eq!(
                (row.dimension.as_str(), row.result.as_str()),
                (dimension, "not measured")
            );
            assert_eq!(
                (row.metric, row.custom, row.evidence, row.source),
                (None, None, None, None)
            );
        }
    }

    #[test]
    fn the_wordings_of_an_expected_change_are_its_values() {
        let written = [
            ("falls", "decrease"),
            ("stays", "no change"),
            ("does not rise", "no increase"),
            (
                "unnoticed faults do not rise in any function",
                "no increase",
            ),
            (
                "no routine above its limit gets worse",
                "no increase above limit",
            ),
            ("no increase", "no increase"),
        ];
        for (wording, value) in written {
            let row = one(json!({"lens": "Size", "expected": wording}));
            assert_eq!(row.expected.as_deref(), Some(value), "{wording}");
        }
        assert_eq!(one(json!({"lens": "Size"})).expected, None);
        let why = why(json!({"lens": "Size", "expected": "rises"}), &[]);
        assert!(
            why.contains("page.html, lens \"Size\"") && why.contains("\"rises\""),
            "{why}"
        );
    }

    #[test]
    fn the_four_values_of_moved_are_results() {
        let at = |moved: Value, before: i64, after: i64| {
            let row = one(
                json!({"lens": "Size", "measure": "tokens of the files in scope",
                "before": before, "after": after, "expected": "falls", "moved": moved, "measured": true}),
            );
            row.result
        };
        assert_eq!(at(json!(true), 2, 1), "as expected");
        assert_eq!(at(json!(false), 2, 2), "unchanged");
        assert_eq!(at(json!(false), 1, 2), "not as expected");
        assert_eq!(at(Value::Null, 1, 2), "not judged");
    }

    #[test]
    fn the_row_of_planted_faults_is_three_metrics() {
        let rows = rows(json!({"lens": "Protection",
            "measure": "planted faults in the functions of the step: noticed; unnoticed; neither",
            "before": "20; 110; 1", "after": "23; 108; 1",
            "expected": "unnoticed faults do not rise in any function", "moved": true,
            "measured": true, "command": "lesscode-core step check"}))
        .unwrap();
        let seen: Vec<_> = rows
            .iter()
            .map(|r| {
                (
                    r.metric.clone().unwrap(),
                    r.before.clone(),
                    r.after.clone(),
                    r.expected.clone(),
                    r.result.clone(),
                )
            })
            .collect();
        assert_eq!(
            seen,
            vec![
                (
                    "mutants-killed".into(),
                    Some(json!(20)),
                    Some(json!(23)),
                    None,
                    "not judged".into()
                ),
                (
                    "mutants-survived".into(),
                    Some(json!(110)),
                    Some(json!(108)),
                    Some("no increase".into()),
                    "as expected".into()
                ),
                (
                    "mutants-not-judged".into(),
                    Some(json!(1)),
                    Some(json!(1)),
                    None,
                    "unchanged".into()
                ),
            ]
        );
        assert!(rows
            .iter()
            .all(|r| r.dimension == "test-strength" && r.evidence.as_deref() == Some("measured")));
    }

    #[test]
    fn a_test_suite_that_does_not_pass_fails() {
        let row = one(
            json!({"lens": "Behaviour kept", "measure": "your tests on the code, with no fault planted",
            "before": "pass", "after": "do not pass", "expected": "stays", "moved": false, "measured": true}),
        );
        assert_eq!(
            (row.before, row.after),
            (Some(json!("pass")), Some(json!("fail")))
        );
        assert_eq!(row.result, "not as expected");
    }

    #[test]
    fn a_handed_in_row_is_reported() {
        let row = one(
            json!({"lens": "State", "measure": "ways the state can be written", "before": 16,
            "after": 6, "expected": "falls", "moved": true, "measured": true, "command": "c", "handed_in": true}),
        );
        assert_eq!(
            (row.metric.as_deref(), row.evidence.as_deref()),
            (Some("representable-states"), Some("reported"))
        );
    }

    #[test]
    fn a_wording_without_a_term_is_a_custom_metric_with_its_definition() {
        let lens = json!({"lens": "State", "measure": "ways T can be written", "before": 16, "after": 6,
            "expected": "falls", "moved": true, "measured": true, "command": "c", "handed_in": true});
        let defined = [Custom {
            label: "Ways  t can be WRITTEN".into(),
            definition: "Counted by hand.".into(),
        }];
        let rows = map_row(bundled().unwrap(), &lens, "page.html", &defined).unwrap();
        let custom = rows[0].custom.clone().unwrap();
        assert_eq!(
            (rows[0].metric.as_deref(), custom.label.as_str()),
            (None, "ways T can be written")
        );
        assert_eq!(custom.definition, "Counted by hand.");
        let why = why(lens, &[]);
        assert!(
            why.starts_with("page.html, lens \"State\": \"ways T can be written\": "),
            "{why}"
        );
        assert!(why.contains("no definition under custom"), "{why}");
    }

    #[test]
    fn a_metric_named_by_id_must_be_under_the_dimension() {
        let row = one(
            json!({"lens": "Size", "metric": "token-count", "measure": "whatever", "before": 2,
            "after": 1, "expected": "falls", "moved": true, "measured": true}),
        );
        assert_eq!(row.metric.as_deref(), Some("token-count"));
        let why = why(
            json!({"lens": "Size", "metric": "call-edges", "measured": true}),
            &[],
        );
        assert!(
            why.contains("call-edges") && why.contains("dimension size"),
            "{why}"
        );
    }

    #[test]
    fn a_lens_that_names_no_dimension_is_refused() {
        let why = why(json!({"lens": "Happiness", "measured": false}), &[]);
        assert_eq!(
            why,
            "page.html, lens \"Happiness\": the vocabulary has no dimension of this name"
        );
        let why = why_group();
        assert!(why.contains("\"simplicity\""), "{why}");
    }

    /// A group is not a dimension.
    fn why_group() -> String {
        why(json!({"lens": "simplicity", "measured": false}), &[])
    }

    fn stated(rows: Value) -> Result<Vec<MetricRow>, Refused> {
        let rows: Vec<StatedMetric> = serde_json::from_value(rows).unwrap();
        stated_rows(bundled().unwrap(), &rows, "step.json")
    }

    fn stated_why(row: Value) -> String {
        stated(json!([row])).unwrap_err().to_string()
    }

    #[test]
    fn a_stated_row_is_reported_and_takes_its_dimension_from_its_metric() {
        let rows = stated(json!([
            {"metric": "representable-states", "before": 16, "after": 6, "expected": "falls", "command": "R173"},
            {"metric": "test-result", "dimension": "behaviour-preservation", "detail": "542 tests",
             "before": "pass", "after": "pass", "expected": "stays"},
            {"metric": "cyclomatic-complexity", "before": 1, "after": 3, "expected": "no increase above limit"},
            {"metric": "mutants-killed", "before": 4, "after": 4, "expected": "no increase"},
        ]))
        .unwrap();
        let seen: Vec<_> = rows
            .iter()
            .map(|r| {
                (
                    r.dimension.as_str(),
                    r.expected.as_deref(),
                    r.result.as_str(),
                )
            })
            .collect();
        assert_eq!(
            seen,
            vec![
                ("mutable-state", Some("decrease"), "as expected"),
                ("behaviour-preservation", Some("no change"), "as expected"),
                (
                    "function-complexity",
                    Some("no increase above limit"),
                    "not judged"
                ),
                ("test-strength", Some("no increase"), "as expected"),
            ]
        );
        assert!(rows
            .iter()
            .all(|r| r.evidence.as_deref() == Some("reported")));
        assert_eq!(
            (rows[0].source.as_deref(), rows[1].detail.as_deref()),
            (Some("R173"), Some("542 tests"))
        );
    }

    #[test]
    fn a_stated_custom_metric_needs_its_dimension_and_definition() {
        let custom = json!({"label": "tokens more than before", "definition": "Tokens added."});
        let rows = stated(json!([{"custom": custom, "dimension": "size", "before": 0, "after": 57, "expected": "falls"}])).unwrap();
        assert_eq!(
            (rows[0].dimension.as_str(), rows[0].result.as_str()),
            ("size", "not as expected")
        );
        assert_eq!(
            stated_why(json!({"custom": custom})),
            "step.json: metrics[0]: a custom metric states its dimension"
        );
        let why = stated_why(json!({"custom": custom, "dimension": "simplicity"}));
        assert_eq!(
            why,
            "step.json: metrics[0]: simplicity: the vocabulary has no dimension of this id"
        );
        let why =
            stated_why(json!({"custom": {"label": "x", "definition": " "}, "dimension": "size"}));
        assert!(
            why.ends_with("a custom metric states its label and its definition"),
            "{why}"
        );
        let why = stated_why(json!({"custom": custom, "dimension": "size", "before": "many"}));
        assert!(
            why.ends_with("\"many\" stands where a custom metric has a number"),
            "{why}"
        );
    }

    #[test]
    fn an_unknown_term_and_a_metric_under_another_dimension_are_refused_with_the_term() {
        let why = stated_why(json!({"metric": "branch-count"}));
        assert_eq!(
            why,
            "step.json: metrics[0]: branch-count: the vocabulary has no term of this id"
        );
        let why = stated_why(json!({"metric": "call-edges", "dimension": "size"}));
        assert_eq!(why, "step.json: metrics[0]: call-edges: the metric is under the dimension call-graph, not under size");
        let why = stated_why(json!({"metric": "verdict"}));
        assert_eq!(
            why,
            "step.json: metrics[0]: verdict: the term is no metric of a dimension"
        );
        let why = stated_why(json!({"metric": "test-result", "after": "do not pass"}));
        assert_eq!(
            why,
            "step.json: metrics[0]: test-result: \"do not pass\" is not a value of the metric"
        );
    }

    #[test]
    fn a_stated_row_with_both_kinds_of_metric_or_neither_is_refused() {
        let both = json!({"metric": "call-edges", "custom": {"label": "x", "definition": "y"}, "dimension": "call-graph"});
        assert_eq!(
            stated_why(both),
            "step.json: metrics[0]: the row has both a metric and a custom metric"
        );
        assert_eq!(
            stated_why(json!({"before": 1})),
            "step.json: metrics[0]: the row has neither a metric nor a custom metric"
        );
    }

    #[test]
    fn where_the_numbers_cannot_say_the_stated_moved_is_taken() {
        let rows = stated(json!([
            {"metric": "call-edges", "before": 3, "after": 5, "expected": "no increase above limit", "moved": true},
            {"metric": "call-edges", "before": 3, "after": 2}
        ]))
        .unwrap();
        assert_eq!(
            (rows[0].result.as_str(), rows[1].result.as_str()),
            ("as expected", "not judged")
        );
    }
}
