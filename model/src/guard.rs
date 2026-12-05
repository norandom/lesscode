//! The endpoint guard's measures and decision (spec `model-seam`,
//! Requirement 11): what one measurement observed, the six measures, the
//! tolerances set from the spread of the unchanged endpoint, what moved, and
//! the three verdicts. Pure: it reads counts and a record of calls and
//! returns values; it makes no call and writes no file.

use crate::measure::Counts;
use crate::repair::Outcome;
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::io;
use std::path::Path;

/// The sizes of measurement that have tolerances: a short check, a full
/// measurement, and a full measurement pooled with a run's own counts.
pub const SIZES: [u32; 3] = [5, 20, 40];

/// The counts of trials, each one `with_repairs` on a task of a point's set.
/// A file of a run's counts may hold more fields (the JSON of `measure`).
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default, Serialize, Deserialize)]
pub struct TrialCounts {
    pub trials: u32,
    pub not_run: u32,
    pub first_passed: u32,
    pub passed: u32,
}

impl TrialCounts {
    /// Counts one trial by its outcome, as `measure` counts it.
    pub fn add(&mut self, outcome: &Outcome) {
        self.trials += 1;
        match outcome {
            Outcome::Accepted { attempts, .. } => {
                self.passed += 1;
                self.first_passed += u32::from(attempts.len() == 1);
            }
            Outcome::Rejected { .. } => {}
            Outcome::Failed { .. } => self.not_run += 1,
        }
    }
}

impl From<&Counts> for TrialCounts {
    fn from(counts: &Counts) -> Self {
        TrialCounts {
            trials: counts.trials,
            not_run: counts.not_run,
            first_passed: counts.first_passed,
            passed: counts.passed,
        }
    }
}

/// One measurement: the counts of its trials and what the record of its
/// calls says.
#[derive(Debug, Clone, PartialEq, Default, Serialize, Deserialize)]
pub struct Observed {
    pub trials: u32,
    /// The endpoint failed the trial.
    pub not_run: u32,
    pub first_passed: u32,
    /// Within the repairs allowed.
    pub passed: u32,
    /// The calls answered, as `measure` counts them.
    pub calls: u32,
    /// The calls answered according to the record: the base of the share
    /// cut off.
    pub answered: u32,
    pub cut_off: u32,
    /// The seconds of each answered call, waits included.
    pub call_seconds: Vec<f64>,
    /// The distinct model names the endpoint reported; empty when none was.
    pub reported: Vec<String>,
}

/// A record that cannot be read, with the line that says why.
fn record_error(record: &Path, line: usize, problem: impl std::fmt::Display) -> io::Error {
    io::Error::new(
        io::ErrorKind::InvalidData,
        format!("{}, line {line}: {problem}", record.display()),
    )
}

impl Observed {
    /// One measurement from the counts of its trials and the record of their
    /// calls. A record that does not exist holds no call; a line without
    /// `reported_model` reads as "not reported".
    pub fn from_record(counts: &TrialCounts, record: &Path) -> io::Result<Observed> {
        let text = match std::fs::read_to_string(record) {
            Err(problem) if problem.kind() == io::ErrorKind::NotFound => String::new(),
            read => read?,
        };
        let mut observed = Observed {
            trials: counts.trials,
            not_run: counts.not_run,
            first_passed: counts.first_passed,
            passed: counts.passed,
            ..Observed::default()
        };
        for (at, line) in text.lines().enumerate() {
            if line.trim().is_empty() {
                continue;
            }
            let line: Value = serde_json::from_str(line)
                .map_err(|problem| record_error(record, at + 1, problem))?;
            if line["ok"] != true {
                continue;
            }
            observed.answered += 1;
            observed.cut_off += u32::from(line["stop"] == "cut_off");
            let seconds = line["seconds"].as_f64();
            observed.call_seconds.push(
                seconds.ok_or_else(|| {
                    record_error(record, at + 1, "an answered call without seconds")
                })?,
            );
            if let Some(name) = line["reported_model"].as_str() {
                observed.reported.push(name.to_owned());
            }
        }
        observed.calls = observed.answered;
        observed.reported.sort();
        observed.reported.dedup();
        Ok(observed)
    }

    /// Two measurements of the same endpoint counted as one.
    pub fn plus(&self, other: &Observed) -> Observed {
        let mut reported: Vec<String> = self
            .reported
            .iter()
            .chain(&other.reported)
            .cloned()
            .collect();
        reported.sort();
        reported.dedup();
        Observed {
            trials: self.trials + other.trials,
            not_run: self.not_run + other.not_run,
            first_passed: self.first_passed + other.first_passed,
            passed: self.passed + other.passed,
            calls: self.calls + other.calls,
            answered: self.answered + other.answered,
            cut_off: self.cut_off + other.cut_off,
            call_seconds: self
                .call_seconds
                .iter()
                .chain(&other.call_seconds)
                .copied()
                .collect(),
            reported,
        }
    }

    /// The six measures, in the order of `Measure::ALL`. Shares of trials
    /// are taken over the trials that ran.
    pub fn values(&self) -> [f64; 6] {
        let ran = f64::from(self.trials.saturating_sub(self.not_run));
        let share = |part: u32, whole: f64| {
            if whole > 0.0 {
                f64::from(part) / whole
            } else {
                0.0
            }
        };
        let per_accepted = match self.passed {
            0 => f64::INFINITY,
            passed => f64::from(self.calls) / f64::from(passed),
        };
        [
            share(self.first_passed, ran),
            share(self.passed, ran),
            share(self.not_run, f64::from(self.trials)),
            share(self.cut_off, f64::from(self.answered)),
            per_accepted,
            median(&self.call_seconds),
        ]
    }
}

/// Several measurements of the same endpoint counted as one: the pooled
/// reference is the adoption's eleven measurements of 20 trials.
pub fn pooled(measurements: &[Observed]) -> Observed {
    measurements
        .iter()
        .fold(Observed::default(), |all, one| all.plus(one))
}

/// The middle value, or the mean of the two middle ones. With no value it is
/// infinitely high, which lies outside every tolerance.
pub fn median(of: &[f64]) -> f64 {
    if of.is_empty() {
        return f64::INFINITY;
    }
    let mut sorted = of.to_vec();
    sorted.sort_by(f64::total_cmp);
    let middle = sorted.len() / 2;
    match sorted.len() % 2 {
        1 => sorted[middle],
        _ => (sorted[middle - 1] + sorted[middle]) / 2.0,
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Measure {
    FirstReply,
    PassedWithinRepairs,
    NotRun,
    CutOff,
    CallsPerAccepted,
    MedianCallSeconds,
}

impl Measure {
    pub const ALL: [Measure; 6] = [
        Measure::FirstReply,
        Measure::PassedWithinRepairs,
        Measure::NotRun,
        Measure::CutOff,
        Measure::CallsPerAccepted,
        Measure::MedianCallSeconds,
    ];

    pub fn words(self) -> &'static str {
        match self {
            Measure::FirstReply => "first-reply share",
            Measure::PassedWithinRepairs => "share passed within repairs",
            Measure::NotRun => "share of trials not run",
            Measure::CutOff => "share of answered calls cut off",
            Measure::CallsPerAccepted => "calls per accepted answer",
            Measure::MedianCallSeconds => "median seconds per answered call",
        }
    }

    /// Whether a higher value is worse; for the two shares that passed, a
    /// lower one is.
    fn worse_up(self) -> bool {
        !matches!(self, Measure::FirstReply | Measure::PassedWithinRepairs)
    }

    /// Whether the tolerance is relative to the reference's value rather
    /// than a distance from it.
    fn relative(self) -> bool {
        matches!(self, Measure::CallsPerAccepted | Measure::MedianCallSeconds)
    }

    /// The failure shares, whose tolerance is at least two trials' worth.
    fn floored(self) -> bool {
        matches!(self, Measure::NotRun | Measure::CutOff)
    }

    /// The value past which this measure has moved towards worse.
    pub fn limit(self, reference: f64, tolerance: f64) -> f64 {
        match (self.relative(), self.worse_up()) {
            (true, _) => reference * (1.0 + tolerance),
            (false, true) => reference + tolerance,
            (false, false) => reference - tolerance,
        }
    }

    /// Whether `value` lies beyond the limit, towards worse. An endpoint that
    /// got better is never a breach.
    pub fn beyond(self, value: f64, limit: f64) -> bool {
        if self.worse_up() {
            value > limit
        } else {
            value < limit
        }
    }
}

/// The tolerances for one size of measurement, in the order of
/// `Measure::ALL`: absolute for shares, relative for calls and seconds; and
/// how many measurements of the spread they came from.
#[derive(Debug, Clone, PartialEq)]
pub struct Tolerances {
    pub trials: u32,
    pub of: [f64; 6],
    pub from: usize,
}

/// The rule as gated (revision 3): for each measure, the largest distance of
/// a measurement of the unchanged endpoint from the reference, in either
/// direction, plus one trial's worth for a share or a tenth for a relative
/// measure; the two failure shares then at least two trials' worth.
pub fn tolerances(reference: &Observed, spread: &[Observed], trials: u32) -> Tolerances {
    let at = reference.values();
    let values: Vec<[f64; 6]> = spread.iter().map(Observed::values).collect();
    let per_trial = 1.0 / f64::from(trials);
    let of = Measure::ALL.map(|measure| {
        let i = measure as usize;
        let largest = values
            .iter()
            .map(|value| value[i])
            .filter(|value| value.is_finite())
            .map(|value| match measure.relative() {
                true => (value / at[i] - 1.0).abs(),
                false => (value - at[i]).abs(),
            })
            .fold(0.0_f64, f64::max);
        let tolerance = largest + if measure.relative() { 0.1 } else { per_trial };
        match measure.floored() {
            true => tolerance.max(2.0 * per_trial),
            false => tolerance,
        }
    });
    Tolerances {
        trials,
        of,
        from: spread.len(),
    }
}

/// The tolerances a measurement of `trials` trials is held against: those of
/// the largest size not above it, so a run of 33 trials is held against the
/// tolerances for 20. None below the smallest size: such counts are reported
/// and not compared.
pub fn for_size(tolerances: &[Tolerances], trials: u32) -> Option<&Tolerances> {
    tolerances
        .iter()
        .filter(|tolerance| tolerance.trials <= trials)
        .max_by_key(|tolerance| tolerance.trials)
}

/// A measure that moved beyond its tolerance, or a reported name the
/// reference does not hold (no tolerance then).
#[derive(Debug, Clone, PartialEq)]
pub struct Moved {
    pub measure: String,
    pub now: String,
    pub reference: String,
    pub tolerance: Option<f64>,
    pub limit: Option<f64>,
}

/// A value as reports show it.
pub fn shown(value: f64) -> String {
    match value.is_finite() {
        true => format!("{value:.4}"),
        false => "infinite".to_owned(),
    }
}

/// The names reported, as reports show them.
pub fn names(reported: &[String]) -> String {
    match reported.is_empty() {
        true => "none reported".to_owned(),
        false => reported.join(", "),
    }
}

/// A name reported now that the reference does not hold: a breach at once,
/// whatever the size (11.6). A reference that holds no name is matched only
/// by no name; no name now is "not reported" and matches any reference.
pub fn renamed(reference: &Observed, now: &Observed) -> Option<Moved> {
    let unknown = now
        .reported
        .iter()
        .any(|name| !reference.reported.contains(name));
    unknown.then(|| Moved {
        measure: "reported model name".to_owned(),
        now: names(&now.reported),
        reference: names(&reference.reported),
        tolerance: None,
        limit: None,
    })
}

/// What moved towards worse: a name the reference does not hold first, then
/// each measure beyond its tolerance with its value, reference, tolerance and
/// limit.
pub fn moved(reference: &Observed, now: &Observed, tolerance: &Tolerances) -> Vec<Moved> {
    let (at, value) = (reference.values(), now.values());
    let beyond = Measure::ALL.into_iter().filter_map(|measure| {
        let i = measure as usize;
        let limit = measure.limit(at[i], tolerance.of[i]);
        measure.beyond(value[i], limit).then(|| Moved {
            measure: measure.words().to_owned(),
            now: shown(value[i]),
            reference: shown(at[i]),
            tolerance: Some(tolerance.of[i]),
            limit: Some(limit),
        })
    });
    renamed(reference, now).into_iter().chain(beyond).collect()
}

#[derive(Debug, Clone, PartialEq)]
pub enum GuardVerdict {
    AsAtReference,
    Lowered,
    NoValidReference { why: String },
}

impl GuardVerdict {
    pub fn words(&self) -> &'static str {
        match self {
            GuardVerdict::AsAtReference => "endpoint as at the reference",
            GuardVerdict::Lowered => "endpoint lowered the process",
            GuardVerdict::NoValidReference { .. } => "no valid reference",
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::repair::Attempt;
    use crate::request::Stop;

    /// A measurement whose answered calls each took `seconds`.
    fn observed(trials: u32, not_run: u32, first: u32, passed: u32, calls: u32) -> Observed {
        Observed {
            trials,
            not_run,
            first_passed: first,
            passed,
            calls,
            answered: calls,
            cut_off: 0,
            call_seconds: vec![1.0; calls as usize],
            reported: vec!["model-a".to_owned()],
        }
    }

    fn with_seconds(mut observed: Observed, seconds: f64) -> Observed {
        observed.call_seconds = vec![seconds; observed.answered as usize];
        observed
    }

    fn close(left: f64, right: f64) -> bool {
        (left - right).abs() < 1e-12
    }

    fn words(moved: &[Moved]) -> Vec<&str> {
        moved.iter().map(|one| one.measure.as_str()).collect()
    }

    #[test]
    fn the_tolerance_is_the_largest_distance_in_the_spread_plus_one_trial_or_a_tenth() {
        let reference = observed(20, 0, 18, 20, 22);
        let mut cut = with_seconds(observed(20, 0, 16, 20, 24), 1.2);
        cut.cut_off = 3;
        let better = with_seconds(observed(20, 0, 20, 18, 20), 0.9);
        let rule = tolerances(&reference, &[cut, better], 20);

        assert_eq!((rule.trials, rule.from), (20, 2));
        // first reply 0.9 against 0.8 and 1.0; passed 1.0 against 0.9.
        assert!(close(rule.of[0], 0.1 + 0.05), "{:?}", rule.of);
        assert!(close(rule.of[1], 0.1 + 0.05), "{:?}", rule.of);
        // no trial failed: the floor of two trials' worth.
        assert!(close(rule.of[2], 0.1), "{:?}", rule.of);
        // 3 of 24 calls cut off, above the floor.
        assert!(close(rule.of[3], 3.0 / 24.0 + 0.05), "{:?}", rule.of);
        // calls per accepted answer 1.1 against 1.2 and 20 / 18.
        assert!(close(rule.of[4], (1.2 / 1.1 - 1.0) + 0.1), "{:?}", rule.of);
        // median seconds 1.0 against 1.2 and 0.9.
        assert!(close(rule.of[5], 0.2 + 0.1), "{:?}", rule.of);
    }

    #[test]
    fn the_failure_shares_have_a_floor_of_two_trials_at_each_size() {
        for (size, one_trial) in [(5, 0.2), (20, 0.05), (40, 0.025)] {
            let unchanged = observed(size, 0, size, size, size);
            let rule = tolerances(&unchanged, std::slice::from_ref(&unchanged), size);
            assert!(close(rule.of[0], one_trial), "{size}: {:?}", rule.of);
            assert!(close(rule.of[2], 2.0 * one_trial), "{size}: {:?}", rule.of);
            assert!(close(rule.of[3], 2.0 * one_trial), "{size}: {:?}", rule.of);
            assert!(close(rule.of[5], 0.1), "{size}: {:?}", rule.of);
        }
        // One failed trial in 40 and one cut-off call in 40 stay inside the floor.
        let reference = observed(40, 0, 40, 40, 40);
        let rule = tolerances(&reference, std::slice::from_ref(&reference), 40);
        let mut now = observed(40, 1, 39, 39, 39);
        now.cut_off = 1;
        assert_eq!(moved(&reference, &now, &rule), []);
        // Two of 40 trials not run and two of 40 answered calls cut off.
        let mut two = observed(40, 2, 38, 38, 40);
        two.cut_off = 2;
        assert_eq!(
            moved(&reference, &two, &rule),
            [],
            "the floor at 40 is 0.05"
        );
        let three = observed(40, 3, 37, 37, 37);
        assert_eq!(
            words(&moved(&reference, &three, &rule)),
            ["share of trials not run"]
        );
    }

    #[test]
    fn a_better_endpoint_is_no_breach_and_a_worse_one_names_what_moved() {
        let reference = observed(20, 1, 15, 18, 25);
        let unchanged = reference.clone();
        let rule = tolerances(&reference, &[unchanged], 20);
        let better = with_seconds(observed(20, 0, 20, 20, 20), 0.1);
        assert_eq!(moved(&reference, &better, &rule), []);

        let mut worse = with_seconds(observed(20, 6, 4, 8, 30), 3.0);
        worse.cut_off = 6;
        assert_eq!(
            words(&moved(&reference, &worse, &rule)),
            [
                "first-reply share",
                "share passed within repairs",
                "share of trials not run",
                "share of answered calls cut off",
                "calls per accepted answer",
                "median seconds per answered call",
            ]
        );
        let slow = &moved(&reference, &with_seconds(reference.clone(), 1.5), &rule)[0];
        assert_eq!(slow.measure, "median seconds per answered call");
        assert_eq!(
            (slow.now.as_str(), slow.reference.as_str()),
            ("1.5000", "1.0000")
        );
        assert!(close(slow.tolerance.unwrap(), 0.1));
        assert!(close(slow.limit.unwrap(), 1.1));
    }

    #[test]
    fn the_median_of_odd_even_and_no_calls() {
        assert_eq!(median(&[3.0, 1.0, 2.0]), 2.0);
        assert_eq!(median(&[4.0, 1.0, 3.0, 2.0]), 2.5);
        assert_eq!(median(&[]), f64::INFINITY);
        // No answered call: the median and the calls per accepted answer are
        // infinitely high, and outside their tolerances.
        let reference = observed(5, 0, 5, 5, 5);
        let rule = tolerances(&reference, std::slice::from_ref(&reference), 5);
        let silent = Observed {
            trials: 5,
            not_run: 5,
            ..Observed::default()
        };
        assert_eq!(silent.values()[4..], [f64::INFINITY, f64::INFINITY]);
        let what = moved(&reference, &silent, &rule);
        assert!(
            words(&what).contains(&"median seconds per answered call"),
            "{what:?}"
        );
        assert_eq!(what.last().unwrap().now, "infinite");
    }

    #[test]
    fn a_run_of_33_trials_is_held_against_the_tolerances_for_20() {
        let reference = observed(20, 0, 20, 20, 20);
        let all: Vec<Tolerances> = SIZES
            .iter()
            .map(|size| tolerances(&reference, &[], *size))
            .collect();
        let size_for = |trials| for_size(&all, trials).map(|rule| rule.trials);
        assert_eq!(size_for(33), Some(20));
        assert_eq!(size_for(5), Some(5));
        assert_eq!(size_for(19), Some(5));
        assert_eq!(size_for(20), Some(20));
        assert_eq!(size_for(40), Some(40));
        assert_eq!(size_for(53), Some(40));
    }

    #[test]
    fn counts_below_five_trials_are_not_compared() {
        let reference = observed(20, 0, 20, 20, 20);
        let all: Vec<Tolerances> = SIZES
            .iter()
            .map(|size| tolerances(&reference, &[], *size))
            .collect();
        for trials in 0..5 {
            assert_eq!(for_size(&all, trials), None, "{trials}");
        }
    }

    #[test]
    fn a_reported_name_outside_the_reference_is_a_breach_at_once() {
        let reference = observed(20, 0, 20, 20, 20);
        let rule = tolerances(&reference, std::slice::from_ref(&reference), 20);
        let mut renamed_now = reference.clone();
        renamed_now.reported = vec!["model-a".to_owned(), "model-b".to_owned()];
        let what = moved(&reference, &renamed_now, &rule);
        assert_eq!(words(&what), ["reported model name"]);
        assert_eq!(
            (what[0].now.as_str(), what[0].reference.as_str()),
            ("model-a, model-b", "model-a")
        );
        assert_eq!((what[0].tolerance, what[0].limit), (None, None));
        // Even in counts too small to compare.
        let mut small = observed(2, 0, 2, 2, 2);
        small.reported = vec!["model-b".to_owned()];
        assert!(renamed(&reference, &small).is_some());
        // A reference that holds no name is matched only by no name.
        let mut nameless = reference.clone();
        nameless.reported.clear();
        assert!(renamed(&nameless, &reference).is_some());
        assert!(renamed(&nameless, &nameless).is_none());
    }

    fn scratch(name: &str, text: &str) -> std::path::PathBuf {
        let path = std::env::temp_dir().join(format!(
            "lesscode-model-guard-{name}-{}.jsonl",
            std::process::id()
        ));
        std::fs::write(&path, text).unwrap();
        path
    }

    #[test]
    fn a_record_line_without_a_reported_name_reads_as_not_reported() {
        let record = scratch(
            "not-reported",
            "{\"ok\": true, \"stop\": \"complete\", \"seconds\": 0.04, \"reported_model\": \"model-a\"}\n\
             {\"ok\": true, \"stop\": \"cut_off\", \"seconds\": 0.09}\n\
             {\"ok\": false, \"failure\": \"refused\", \"seconds\": 0.01}\n",
        );
        let counts = TrialCounts {
            trials: 2,
            not_run: 1,
            first_passed: 0,
            passed: 0,
        };
        let read = Observed::from_record(&counts, &record).unwrap();
        let _ = std::fs::remove_file(&record);
        assert_eq!(read.reported, ["model-a"]);
        assert_eq!((read.calls, read.answered, read.cut_off), (2, 2, 1));
        assert_eq!(read.call_seconds, [0.04, 0.09]);

        let record = scratch(
            "none-reported",
            "{\"ok\": true, \"stop\": \"complete\", \"seconds\": 0.04}\n",
        );
        let earlier = Observed::from_record(&counts, &record).unwrap();
        let _ = std::fs::remove_file(&record);
        assert!(earlier.reported.is_empty());
        assert!(
            renamed(&read, &earlier).is_none(),
            "not reported is no other name"
        );

        let missing = std::env::temp_dir().join("lesscode-model-guard-no-such-record.jsonl");
        assert_eq!(
            Observed::from_record(&counts, &missing).unwrap().answered,
            0
        );
    }

    #[test]
    fn the_pooled_reference_counts_eleven_measurements_as_one() {
        let one = with_seconds(observed(20, 0, 18, 20, 22), 2.0);
        let mut other = with_seconds(observed(20, 1, 19, 19, 19), 4.0);
        other.reported = vec!["model-b".to_owned()];
        let mut all = vec![one.clone()];
        all.extend(std::iter::repeat_n(other.clone(), 10));
        let reference = pooled(&all);
        assert_eq!(
            (
                reference.trials,
                reference.not_run,
                reference.first_passed,
                reference.passed
            ),
            (220, 10, 208, 210)
        );
        assert_eq!((reference.calls, reference.answered), (212, 212));
        assert_eq!(reference.call_seconds.len(), 212);
        assert_eq!(
            reference.values()[5],
            4.0,
            "the median over every answered call"
        );
        assert_eq!(reference.reported, ["model-a", "model-b"]);
        assert_eq!(one.plus(&other), pooled(&[one, other]));
    }

    #[test]
    fn trial_counts_are_counted_as_measure_counts_them() {
        let attempt = Attempt {
            passed: true,
            reasons: vec![],
            stop: Stop::Complete,
            input_tokens: 0,
            output_tokens: 0,
        };
        let reply = crate::request::Reply {
            text: String::new(),
            stop: Stop::Complete,
            input_tokens: 0,
            output_tokens: 0,
            reasoning_tokens: None,
            cached_input_tokens: None,
            structured: None,
            seconds: 0.0,
            waits: vec![],
            sent: crate::request::Sent {
                host: String::new(),
                model: String::new(),
                max_output_tokens: 1,
                temperature: None,
                reasoning_level: None,
            },
            reported_model: None,
        };
        let mut counts = TrialCounts::default();
        counts.add(&Outcome::Accepted {
            reply: reply.clone(),
            attempts: vec![attempt.clone()],
        });
        counts.add(&Outcome::Accepted {
            reply: reply.clone(),
            attempts: vec![attempt.clone(), attempt.clone()],
        });
        counts.add(&Outcome::Rejected {
            last: reply,
            attempts: vec![attempt],
        });
        counts.add(&Outcome::Failed {
            error: crate::error::CallError::Config(String::new()),
            attempts: vec![],
        });
        assert_eq!(
            counts,
            TrialCounts {
                trials: 4,
                not_run: 1,
                first_passed: 1,
                passed: 2
            }
        );
    }
}
