//! The endpoint guard around a run (spec `model-seam`, Requirement 11):
//! adopting a reference, and the order of measurements around a run. A short
//! check before and after, the run's own counts from the record of its calls,
//! and a full measurement only when one of them moved. The guard never stops
//! a run; its report says whether the run's results are valid.

use crate::error::CallError;
use crate::guard::{GuardVerdict, Observed, TrialCounts, for_size, moved, renamed, shown};
use crate::guard_report::GuardReport;
use crate::measure::measure;
use crate::notice::Notice;
use crate::reference::{self, Reference, fingerprint};
use crate::repair::Verdict;
use crate::request::{CallRequest, Reply};
use crate::taskset::{Task, TaskSet};
use crate::wait::{Limits, call};
use lesscode_core::regenerator::Endpoint;
use std::collections::BTreeMap;
use std::path::Path;
use std::sync::atomic::{AtomicU64, Ordering};

/// The trials of a short check and of a full measurement.
pub const SHORT: u32 = 5;
pub const FULL: u32 = 20;
/// The adoption as gated, (trials, measurements): the eleven of 20 trials
/// are together the reference.
pub const ADOPTION: [(u32, u32); 3] = [(20, 11), (5, 20), (40, 10)];
/// The calls an adoption may make unless the caller states another number.
pub const MAX_CALLS: u32 = 1_000;

/// What an integration point supplies, in the form `measure` takes.
pub struct Point<'a> {
    pub name: &'a str,
    pub set: &'a TaskSet,
    pub check: &'a mut dyn FnMut(&Task, &str) -> Verdict,
    pub repairs: usize,
}

/// How the guard calls the endpoint: one call at a time through the seam,
/// each measurement's calls recorded in a file of its own.
pub struct Caller<'a> {
    pub endpoint: &'a Endpoint,
    pub limits: Limits,
    pub notice: &'a dyn Notice,
    /// Told a line before an adoption and one after each of its measurements.
    pub told: &'a dyn Fn(&str),
    made: u32,
    limit: Option<u32>,
    stopped: bool,
}

/// Names the temporary records of the guard's own measurements.
static MEASURED: AtomicU64 = AtomicU64::new(0);

impl<'a> Caller<'a> {
    pub fn new(endpoint: &'a Endpoint, notice: &'a dyn Notice, told: &'a dyn Fn(&str)) -> Self {
        Caller {
            endpoint,
            limits: Limits::default(),
            notice,
            told,
            made: 0,
            limit: None,
            stopped: false,
        }
    }

    /// The calls made so far.
    pub fn calls(&self) -> u32 {
        self.made
    }

    /// No call past the limit is made; the trial counts as not run.
    fn call(&mut self, request: &CallRequest, record: &Path) -> Result<Reply, CallError> {
        if self.limit.is_some_and(|limit| self.made >= limit) {
            self.stopped = true;
            return Err(CallError::Config("the call limit is reached".to_owned()));
        }
        self.made += 1;
        call(
            self.endpoint,
            request,
            &self.limits,
            self.notice,
            Some(record),
        )
    }

    /// One measurement of the point, its calls recorded in `record`, which
    /// is started afresh.
    fn measure(
        &mut self,
        point: &mut Point,
        trials: u32,
        record: &Path,
    ) -> std::io::Result<Observed> {
        match std::fs::remove_file(record) {
            Err(problem) if problem.kind() != std::io::ErrorKind::NotFound => return Err(problem),
            _ => {}
        }
        let mut through = |request: &CallRequest| self.call(request, record);
        let counts = measure(&mut through, point.set, point.check, trials, point.repairs);
        Observed::from_record(&TrialCounts::from(&counts), record)
    }

    /// A measurement of the guard's own, its record in a temporary file that
    /// is removed afterwards. A record that cannot be read counts every trial
    /// as not run.
    fn measure_once(&mut self, point: &mut Point, trials: u32) -> Observed {
        let number = MEASURED.fetch_add(1, Ordering::SeqCst);
        let record = std::env::temp_dir().join(format!(
            "lesscode-model-guard-{}-{number}.jsonl",
            std::process::id()
        ));
        let observed = self.measure(point, trials, &record);
        let _ = std::fs::remove_file(&record);
        observed.unwrap_or(Observed {
            trials,
            not_run: trials,
            ..Observed::default()
        })
    }
}

/// Why an adoption wrote no reference.
#[derive(Debug, Clone, PartialEq)]
pub enum AdoptError {
    CallLimit {
        limit: u32,
        measurement: usize,
    },
    NotRun {
        measurement: usize,
        trials: u32,
        not_run: u32,
    },
    Names {
        measurement: usize,
        names: Vec<String>,
    },
    Record(String),
}

impl std::fmt::Display for AdoptError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            AdoptError::CallLimit { limit, measurement } => write!(
                f,
                "stopped at the limit of {limit} calls in measurement {measurement}"
            ),
            AdoptError::NotRun {
                measurement,
                trials,
                not_run,
            } => write!(
                f,
                "measurement {measurement} had {not_run} of {trials} trials not run, more than a fifth"
            ),
            AdoptError::Names { measurement, names } => write!(
                f,
                "the endpoint reported more than one model name by measurement {measurement}: {}",
                names.join(", ")
            ),
            AdoptError::Record(problem) => write!(f, "the record of calls: {problem}"),
        }
    }
}

fn measured_line(index: usize, of: u32, observed: &Observed, calls: u32) -> String {
    let ran = observed.trials.saturating_sub(observed.not_run);
    format!(
        "measurement {index} of {of} ({} trials): first reply passed {} of {ran}, passed {} of {ran}, \
         {} not run, {} of {} answered calls cut off, median {} s per call; {calls} calls so far",
        observed.trials,
        observed.first_passed,
        observed.passed,
        observed.not_run,
        observed.cut_off,
        observed.answered,
        shown(observed.values()[5]),
    )
}

/// Measures the reference and the spread of an unchanged endpoint, one call
/// at a time, and returns the reference with its tolerances. The calls of
/// each measurement go to a file of its own in `records`. No reference when
/// the call limit is reached, when a measurement had more than a fifth of
/// its trials not run, or when more than one model name was reported.
pub fn adopt(
    call: &mut Caller,
    point: &mut Point,
    records: &Path,
    max_calls: u32,
) -> Result<Reference, AdoptError> {
    let problem = |path: &Path, problem: std::io::Error| {
        AdoptError::Record(format!("{}: {problem}", path.display()))
    };
    std::fs::create_dir_all(records).map_err(|p| problem(records, p))?;
    let total: u32 = ADOPTION.iter().map(|(_, times)| times).sum();
    let trials: u32 = ADOPTION.iter().map(|(trials, times)| trials * times).sum();
    (call.told)(&format!(
        "adopting a reference for {}: {total} measurements, {trials} trials (11 of 20, 20 of 5, \
         10 of 40), one call at a time, at most {max_calls} calls",
        point.name
    ));
    call.limit = Some(call.made + max_calls);
    let (mut spread, mut names) = (BTreeMap::<u32, Vec<Observed>>::new(), Vec::new());
    let sizes = ADOPTION
        .iter()
        .flat_map(|&(trials, times)| std::iter::repeat_n(trials, times as usize));
    for (index, trials) in (1..).zip(sizes) {
        let record = records.join(format!("adopt-{index:02}-{trials}.jsonl"));
        let observed = call
            .measure(point, trials, &record)
            .map_err(|p| problem(&record, p))?;
        (call.told)(&measured_line(index, total, &observed, call.made));
        if call.stopped {
            return Err(AdoptError::CallLimit {
                limit: max_calls,
                measurement: index,
            });
        }
        if observed.not_run * 5 > observed.trials {
            let (trials, not_run) = (observed.trials, observed.not_run);
            return Err(AdoptError::NotRun {
                measurement: index,
                trials,
                not_run,
            });
        }
        names.extend(observed.reported.iter().cloned());
        names.sort();
        names.dedup();
        if names.len() > 1 {
            return Err(AdoptError::Names {
                measurement: index,
                names,
            });
        }
        spread.entry(trials).or_default().push(observed);
    }
    call.limit = None;
    let fingerprint = fingerprint(point.set, point.repairs, call.endpoint);
    Ok(Reference::new(point.name, fingerprint, spread))
}

/// The reference held against, or why there is none, and the short check
/// before the run.
pub struct Guard {
    point: String,
    reference: Result<Reference, String>,
    before: Option<Observed>,
}

fn open(path: &Path, call: &Caller, point: &Point) -> Guard {
    let now = fingerprint(point.set, point.repairs, call.endpoint);
    let reference = match reference::read(path) {
        Ok(Some(found)) if found.point != point.name => Err(format!(
            "{} holds the reference of the point {}",
            path.display(),
            found.point
        )),
        Ok(Some(found)) => found.fingerprint.differs(&now).map_or(Ok(found), Err),
        Ok(None) => Err(format!(
            "there is no reference file {}; adopt one with `lesscode-model guard adopt`",
            path.display()
        )),
        Err(problem) => Err(problem),
    };
    Guard {
        point: point.name.to_owned(),
        reference,
        before: None,
    }
}

/// Before a run: the reference read and its fingerprint compared, then a
/// short check. Without a valid reference no check is made.
pub fn begin(reference: &Path, call: &mut Caller, point: &mut Point) -> Guard {
    let mut guard = open(reference, call, point);
    if guard.reference.is_ok() {
        guard.before = Some(call.measure_once(point, SHORT));
    }
    guard
}

/// For a run already made, or for none: the reference read and one short
/// check, as `guard check` makes it.
pub fn check(
    reference: &Path,
    call: &mut Caller,
    point: &mut Point,
    run: Option<(&TrialCounts, &Path)>,
) -> GuardReport {
    open(reference, call, point).end(call, point, run)
}

impl Guard {
    /// After the run: a short check, the run's counts and the record of its
    /// calls (`None` when it made none), a full measurement pooled with the
    /// run's counts only when something moved, and the verdict.
    pub fn end(
        self,
        call: &mut Caller,
        point: &mut Point,
        run: Option<(&TrialCounts, &Path)>,
    ) -> GuardReport {
        let run = run.map(|(counts, record)| {
            Observed::from_record(counts, record).unwrap_or(Observed {
                trials: counts.trials,
                not_run: counts.trials,
                ..Observed::default()
            })
        });
        let mut report = GuardReport::new(self.point, self.before, run);
        let reference = match self.reference {
            Err(why) => return report.decided(GuardVerdict::NoValidReference { why }, Vec::new()),
            Ok(reference) => reference,
        };
        report.after = Some(call.measure_once(point, SHORT));
        let (at, all) = (&reference.reference, &reference.tolerances);
        let checks: Vec<&Observed> = [&report.before, &report.run, &report.after]
            .into_iter()
            .flatten()
            .collect();
        if let Some(name) = checks.iter().find_map(|now| renamed(at, now)) {
            return report
                .with(reference)
                .decided(GuardVerdict::Lowered, vec![name]);
        }
        let quiet = checks.iter().all(|now| {
            for_size(all, now.trials).is_none_or(|rule| moved(at, now, rule).is_empty())
        });
        if quiet {
            return report
                .with(reference)
                .decided(GuardVerdict::AsAtReference, Vec::new());
        }
        let full = call.measure_once(point, FULL);
        let pooled = report
            .run
            .as_ref()
            .map_or_else(|| full.clone(), |run| run.plus(&full));
        let what =
            for_size(all, pooled.trials).map_or_else(Vec::new, |rule| moved(at, &pooled, rule));
        report.full = Some(full);
        let verdict = match what.is_empty() {
            true => GuardVerdict::AsAtReference,
            false => GuardVerdict::Lowered,
        };
        report.with(reference).decided(verdict, what)
    }
}
