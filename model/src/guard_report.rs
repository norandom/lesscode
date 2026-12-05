//! The endpoint guard's report (Requirements 11.9 to 11.12): the verdict,
//! what moved, and every measurement with its values beside the reference
//! and the tolerance it was held against. As lines for the terminal, as JSON
//! for a report that rests on model output, and as an exit code.

use crate::guard::{GuardVerdict, Measure, Moved, Observed, for_size, names, shown};
use crate::protocol::{EXIT_ANSWERED, EXIT_GUARD};
use crate::reference::{Reference, number, summary};
use serde_json::{Value, json};

#[derive(Debug, Clone, PartialEq)]
pub struct GuardReport {
    pub point: String,
    pub verdict: GuardVerdict,
    pub moved: Vec<Moved>,
    pub before: Option<Observed>,
    pub run: Option<Observed>,
    pub after: Option<Observed>,
    pub full: Option<Observed>,
    /// True for "endpoint lowered the process" and "no valid reference": the
    /// run's results are not valid and not stable.
    pub marks_results: bool,
    /// The reference held against, when one was valid.
    pub reference: Option<Reference>,
}

/// One measure of a measurement beside the reference.
struct Row {
    measure: Measure,
    value: f64,
    reference: f64,
    tolerance: f64,
    limit: f64,
    moved: bool,
}

/// The measures of a measurement against the tolerances for its size, and
/// that size; `None` when it is too small to compare.
fn rows(observed: &Observed, reference: &Reference) -> Option<(u32, Vec<Row>)> {
    let rule = for_size(&reference.tolerances, observed.trials)?;
    let (value, at) = (observed.values(), reference.reference.values());
    let rows = Measure::ALL.map(|measure| {
        let i = measure as usize;
        let limit = measure.limit(at[i], rule.of[i]);
        Row {
            measure,
            value: value[i],
            reference: at[i],
            tolerance: rule.of[i],
            limit,
            moved: measure.beyond(value[i], limit),
        }
    });
    Some((rule.trials, rows.into()))
}

fn moved_line(moved: &Moved) -> String {
    let held = match (moved.tolerance, moved.limit) {
        (Some(tolerance), Some(limit)) => {
            format!(", tolerance {}, limit {}", shown(tolerance), shown(limit))
        }
        _ => String::new(),
    };
    format!(
        "moved: {}: {}, reference {}{held}",
        moved.measure, moved.now, moved.reference
    )
}

impl GuardReport {
    pub(crate) fn new(point: String, before: Option<Observed>, run: Option<Observed>) -> Self {
        GuardReport {
            point,
            verdict: GuardVerdict::AsAtReference,
            moved: Vec::new(),
            before,
            run,
            after: None,
            full: None,
            marks_results: false,
            reference: None,
        }
    }

    pub(crate) fn with(self, reference: Reference) -> Self {
        GuardReport {
            reference: Some(reference),
            ..self
        }
    }

    pub(crate) fn decided(self, verdict: GuardVerdict, moved: Vec<Moved>) -> Self {
        GuardReport {
            marks_results: verdict != GuardVerdict::AsAtReference,
            verdict,
            moved,
            ..self
        }
    }

    /// Each measurement made, by name; the full measurement is also pooled
    /// with the run's counts when both exist, which is what was decided on.
    pub fn measurements(&self) -> Vec<(&'static str, Observed)> {
        let made = [
            ("before", &self.before),
            ("run", &self.run),
            ("after", &self.after),
            ("full", &self.full),
        ];
        let mut all: Vec<(&str, Observed)> = made
            .into_iter()
            .filter_map(|(name, observed)| observed.clone().map(|observed| (name, observed)))
            .collect();
        if let (Some(run), Some(full)) = (&self.run, &self.full) {
            all.push(("full_with_run", run.plus(full)));
        }
        all
    }

    fn label(&self, name: &str) -> &'static str {
        match name {
            "before" => "short check before the run",
            "run" => "the run's own calls",
            "after" if self.before.is_some() || self.run.is_some() => "short check after the run",
            "after" => "short check",
            "full" => "full measurement",
            _ => "full measurement with the run's counts",
        }
    }

    /// The verdict, what moved, whether the results are marked, and each
    /// measurement with its values, the reference and the tolerances.
    pub fn lines(&self) -> Vec<String> {
        let mut lines = vec![format!("verdict: {}", self.verdict.words())];
        if let GuardVerdict::NoValidReference { why } = &self.verdict {
            lines.push(format!("  {why}"));
        }
        lines.extend(self.moved.iter().map(moved_line));
        if self.marks_results {
            lines.push(
                "results made under this verdict are marked not valid and not stable".to_owned(),
            );
        }
        if let Some(reference) = &self.reference {
            lines.push(format!(
                "reference: point {}, {} trials, adopted {} by {}",
                reference.point, reference.reference.trials, reference.adopted_utc, reference.tool
            ));
        }
        for (name, observed) in self.measurements() {
            let compared = self.reference.as_ref().and_then(|r| rows(&observed, r));
            let held = compared.as_ref().map_or(String::new(), |(size, _)| {
                format!(", held against the tolerances for {size}")
            });
            lines.push(format!(
                "{} ({} trials{held}):",
                self.label(name),
                observed.trials
            ));
            match compared {
                Some((_, rows)) => lines.extend(rows.iter().map(|row| {
                    format!(
                        "  {}: {} (reference {}, tolerance {}){}",
                        row.measure.words(),
                        shown(row.value),
                        shown(row.reference),
                        shown(row.tolerance),
                        if row.moved { ", moved" } else { "" }
                    )
                })),
                None => lines.extend(
                    Measure::ALL
                        .iter()
                        .zip(observed.values())
                        .map(|(measure, value)| format!("  {}: {}", measure.words(), shown(value))),
                ),
            }
            lines.push(format!("  reported model: {}", names(&observed.reported)));
        }
        lines
    }

    fn measurement_json(&self, observed: &Observed) -> Value {
        let compared = self.reference.as_ref().and_then(|r| rows(observed, r));
        let measures: Vec<Value> = match &compared {
            Some((_, rows)) => rows
                .iter()
                .map(|row| {
                    json!({"measure": row.measure.words(), "value": number(row.value),
                           "reference": number(row.reference), "tolerance": number(row.tolerance),
                           "limit": number(row.limit), "moved": row.moved})
                })
                .collect(),
            None => Measure::ALL
                .iter()
                .zip(observed.values())
                .map(|(measure, value)| json!({"measure": measure.words(), "value": number(value)}))
                .collect(),
        };
        json!({
            "trials": observed.trials, "not_run": observed.not_run,
            "first_passed": observed.first_passed, "passed": observed.passed,
            "calls": observed.calls, "answered": observed.answered, "cut_off": observed.cut_off,
            "reported": observed.reported,
            "held_against": compared.map(|(size, _)| size), "measures": measures,
        })
    }

    /// The same as JSON, for a report that rests on model output (11.12).
    pub fn json(&self) -> Value {
        let why = match &self.verdict {
            GuardVerdict::NoValidReference { why } => Some(why.as_str()),
            _ => None,
        };
        let moved: Vec<Value> = self
            .moved
            .iter()
            .map(|m| {
                json!({"measure": m.measure, "now": m.now, "reference": m.reference,
                       "tolerance": m.tolerance.map(number), "limit": m.limit.map(number)})
            })
            .collect();
        let reference = self.reference.as_ref().map(|r| {
            json!({"adopted_utc": r.adopted_utc, "tool": r.tool,
                   "fingerprint": r.fingerprint.hash, "reference": summary(&r.reference)})
        });
        let measurements: serde_json::Map<String, Value> = self
            .measurements()
            .iter()
            .map(|(name, observed)| ((*name).to_owned(), self.measurement_json(observed)))
            .collect();
        json!({
            "point": self.point, "verdict": self.verdict.words(), "why": why,
            "marks_results": self.marks_results, "moved": moved,
            "reference": reference, "measurements": measurements,
        })
    }

    /// 0 for "endpoint as at the reference"; the guard's own code otherwise.
    pub fn exit(&self) -> u8 {
        match self.verdict {
            GuardVerdict::AsAtReference => EXIT_ANSWERED,
            _ => EXIT_GUARD,
        }
    }
}
