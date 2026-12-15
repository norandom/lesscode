//! Concrete differences survive independently of model coverage. Calibration
//! qualifies predictions only. It cannot establish a reduction verdict.
use super::{domain::TOTAL, effects, Case, Enumeration, Record, Replay};
use effects::Coverage;
use serde::Serialize;

#[derive(Debug, Serialize)]
pub struct Calibration<'a> {
    enumeration: &'a Enumeration,
    differences: Vec<usize>,
    original: Validation,
    candidate: Validation,
}

#[derive(Debug, Serialize)]
pub struct Divergence<'a> {
    pub index: usize,
    pub case: &'a Case,
    pub original: &'a Record,
    pub candidate: &'a Record,
    pub observation: &'static str,
    /// Zero-based position in the named event stream or ordered text.
    pub event: Option<usize>,
}

#[derive(Debug, Serialize)]
pub struct Validation {
    coverage: Option<Coverage>,
    predictions: Vec<Record>,
    mismatches: Vec<usize>,
    refusal: Option<String>,
}

impl Validation {
    pub fn coverage(&self) -> Option<&Coverage> {
        self.coverage.as_ref()
    }

    pub fn predictions(&self) -> &[Record] {
        &self.predictions
    }

    pub fn mismatches(&self) -> &[usize] {
        &self.mismatches
    }

    pub fn refusal(&self) -> Option<&str> {
        self.refusal.as_deref()
    }
}

impl<'a> Calibration<'a> {
    pub fn enumeration(&self) -> &'a Enumeration {
        self.enumeration
    }

    pub fn differences(&self) -> &[usize] {
        &self.differences
    }

    pub fn first(&self) -> Option<Divergence<'a>> {
        self.divergence(*self.differences.first()?)
    }

    pub(super) fn divergence(&self, index: usize) -> Option<Divergence<'a>> {
        let case = self.enumeration.cases().get(index)?;
        let original = &self.enumeration.original().records()[index];
        let candidate = &self.enumeration.candidate().records()[index];
        let (observation, event) = original.difference(candidate)?;
        Some(Divergence {
            index,
            case,
            original,
            candidate,
            observation,
            event,
        })
    }

    pub fn original(&self) -> &Validation {
        &self.original
    }

    pub fn candidate(&self) -> &Validation {
        &self.candidate
    }

    /// Both models cover their own executions. Distinct outcomes can be
    /// faithfully modeled and are still concrete counterexamples.
    pub fn complete(&self) -> bool {
        self.original.refusal.is_none() && self.candidate.refusal.is_none()
    }
}

fn differences(left: &[Record], right: &[Record]) -> Vec<usize> {
    left.iter()
        .zip(right)
        .enumerate()
        .filter_map(|(i, (a, b))| (a != b).then_some(i))
        .collect()
}

fn audit(records: &[Record], predictions: &[Record]) -> (Vec<usize>, Option<String>) {
    let indices = differences(records, predictions);
    let refusal = if records.len() != TOTAL || predictions.len() != TOTAL {
        Some(format!(
            "expected {TOTAL} observations, got {} records and {} predictions",
            records.len(),
            predictions.len()
        ))
    } else {
        indices.first().map(|&i| {
            let (field, event) = records[i]
                .difference(&predictions[i])
                .unwrap_or(("record", None));
            format!("prediction disagrees at case {i}, {field}, event {event:?}")
        })
    };
    (indices, refusal)
}

fn coverage(replay: &Replay) -> Result<Coverage, String> {
    let arm = replay.arm();
    arm.verify_source().map_err(|e| e.to_string())?;
    effects::snapshot(arm.source(), &arm.identity().inputs)
}

pub(super) fn validate(replay: &Replay, cases: &[Case]) -> Validation {
    let mut result = Validation {
        coverage: None,
        predictions: Vec::new(),
        mismatches: Vec::new(),
        refusal: None,
    };
    let predicted = coverage(replay).and_then(|coverage| {
        let records = cases
            .iter()
            .enumerate()
            .map(|(index, case)| {
                coverage
                    .predict(case.input())
                    .map_err(|e| format!("case {index}: {e}"))
            })
            .collect::<Result<Vec<_>, _>>();
        result.coverage = Some(coverage);
        records
    });
    match predicted {
        Err(reason) => result.refusal = Some(reason),
        Ok(records) => {
            (result.mismatches, result.refusal) = audit(replay.records(), &records);
            result.predictions = records;
        }
    }
    result
}

/// Only a complete, stable enumeration can supply the sources and records.
/// Neither external predictions nor replacement observations are accepted.
pub fn calibrate(enumeration: &Enumeration) -> Calibration<'_> {
    let original = enumeration.original();
    let candidate = enumeration.candidate();
    Calibration {
        enumeration,
        differences: differences(original.records(), candidate.records()),
        original: validate(original, enumeration.cases()),
        candidate: validate(candidate, enumeration.cases()),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    fn observations() -> Vec<Record> {
        let wire = br#"["Undecided","undecided",4,["a","b"],{"task_set":"two","check":"",
            "model":"","host":"","quick":false,"repairs":2,"trials":2,"not_run":0,
            "first_passed":1,"passed":1,"calls":0,"output_tokens":0,"seconds":0.0,
            "verdict":"undecided","why":null}]"#;
        (0..TOTAL)
            .map(|_| Record::decode(wire, &[]).unwrap())
            .collect()
    }

    #[test]
    fn shared_wrong_predictions_are_refused_on_each_side() {
        let (original, candidate) = (observations(), observations());
        let mut wrong = observations();
        for index in [0, TOTAL - 1] {
            wrong[index].stderr.push(255);
        }
        for records in [original, candidate] {
            let (mismatches, refusal) = audit(&records, &wrong);
            assert_eq!(mismatches, [0, TOTAL - 1]);
            assert!(refusal.unwrap().contains("stderr"));
        }
    }

    #[test]
    fn truncated_and_malformed_predictions_are_refused() {
        let valid = observations();
        assert_eq!(audit(&valid, &valid), (vec![], None));
        let short = &valid[..TOTAL - 1];
        for (records, predictions) in [(&valid[..], short), (short, short), (short, &valid[..])] {
            assert!(audit(records, predictions).1.is_some());
        }
        let mut report = serde_json::to_value(&valid[0]).unwrap()["output"].take();
        report[2] = json!("4");
        assert!(Record::decode(&serde_json::to_vec(&report).unwrap(), &[]).is_err());
    }

    #[test]
    fn scripted_differences_name_the_event_and_failed_observation() {
        let request = |user| {
            json!({"purpose":"test","system":"","user":user,
            "max_output_tokens":100, "temperature":null,"structure":null})
        };
        let (a, b) = (request("task a"), request("task b"));
        let mut actual = observations();
        let mut predicted = observations();
        let report = serde_json::to_value(&actual[0]).unwrap()["output"].take();
        let script = json!([[a, b], [["a", "good"], ["b", "good"]], "counts", report]);
        let decode = |value: &serde_json::Value| {
            Record::decode(&serde_json::to_vec(value).unwrap(), &[]).unwrap()
        };
        for (i, (field, value, observation, event)) in [
            (0, json!([b, a]), "requests", Some(0)),
            (0, json!([a]), "stop", Some(1)),
            (
                1,
                json!([["b", "good"], ["a", "good"]]),
                "judgments",
                Some(0),
            ),
            (1, json!([["a", "good"]]), "judgments", Some(1)),
            (2, json!("changed counts"), "counts", None),
        ]
        .into_iter()
        .enumerate()
        {
            actual[i] = decode(&script);
            let mut changed = script.clone();
            changed[field] = value;
            predicted[i] = decode(&changed);
            assert!(!actual[i].same_observation(&predicted[i], observation, event));
            assert!(actual[i].same_observation(&decode(&script), observation, event));
            assert_eq!(
                actual[i].difference(&predicted[i]),
                Some((observation, event))
            );
        }
        let (indices, refusal) = audit(&actual, &predicted);
        assert_eq!(indices, [0, 1, 2, 3, 4]);
        assert!(refusal.unwrap().contains("requests"));
    }

    #[test]
    fn changing_each_report_field_invalidates_calibration() {
        let actual = observations();
        let mut predicted = observations();
        for (field, value, observation) in [
            (0, json!("NoVerdict"), "verdict"),
            (1, json!("no verdict"), "verdict"),
            (2, json!(3), "exit"),
            (3, json!(["b", "a"]), "text"),
        ] {
            let mut wire = serde_json::to_value(&actual[field]).unwrap()["output"].take();
            wire[field] = value;
            predicted[field] = Record::decode(&serde_json::to_vec(&wire).unwrap(), &[]).unwrap();
            let event = actual[field].difference(&predicted[field]).unwrap().1;
            assert!(!actual[field].same_observation(&predicted[field], observation, event));
            assert_eq!(
                actual[field].difference(&predicted[field]).unwrap().0,
                observation
            );
        }
        let mut n = 4;
        let mut wire = serde_json::to_value(&actual[0]).unwrap()["output"].take();
        for key in wire[4].as_object().unwrap().clone().keys() {
            let field = &mut wire[4][key];
            let replacement = match key.as_str() {
                "quick" => json!(true),
                "seconds" => json!(-0.0),
                _ if field.is_number() => json!(100),
                _ => json!("changed"),
            };
            let old = field.take();
            *field = replacement;
            predicted[n] = Record::decode(&serde_json::to_vec(&wire).unwrap(), &[]).unwrap();
            let expected = if key == "why" { "explanation" } else { "json" };
            assert_eq!(actual[n].difference(&predicted[n]), Some((expected, None)));
            wire[4][key] = old;
            n += 1;
        }
        assert_eq!(audit(&actual, &predicted).0, (0..n).collect::<Vec<_>>());
    }
}
