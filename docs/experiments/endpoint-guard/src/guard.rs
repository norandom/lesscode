//! The guard as the gate fixes it: one measurement is `measure` of the seam with the record of every
//! call on, plus the model name the endpoint reports; the measures are compared with the reference
//! within one-sided tolerances set from the spread of the unchanged endpoint.

use serde_json::{Value, json};
use std::sync::atomic::{AtomicBool, Ordering};

/// Revision 2 (the owner's design decisions 1 and 2): the sixth measure is the median seconds per
/// answered call, and the tolerances of the two failure shares have a floor of two trials' worth.
pub static REVISION_2: AtomicBool = AtomicBool::new(false);

fn revision_2() -> bool {
    REVISION_2.load(Ordering::Relaxed)
}

pub fn measure_name(i: usize) -> &'static str {
    if i == 5 && revision_2() { "median seconds per answered call" } else { MEASURES[i].0 }
}

fn median(of: &[f64]) -> f64 {
    if of.is_empty() {
        return f64::INFINITY;
    }
    let mut sorted = of.to_vec();
    sorted.sort_by(f64::total_cmp);
    let mid = sorted.len() / 2;
    if sorted.len() % 2 == 1 { sorted[mid] } else { (sorted[mid - 1] + sorted[mid]) / 2.0 }
}

/// One measurement: the seam's counts, what the record of its calls says, and the reported name.
#[derive(Clone, Debug)]
pub struct Observed {
    pub trials: u32,
    pub not_run: u32,
    pub first_passed: u32,
    pub passed: u32,
    pub calls: u32,
    pub seconds: f64,
    /// Lines of the record whose call was answered, and those cut off.
    pub answered: u32,
    pub cut_off: u32,
    pub name: Option<String>,
    /// Seconds of each answered call (revision 2).
    pub call_seconds: Vec<f64>,
}

/// The six measures; `worse_up` says in which direction a change is worse.
pub const MEASURES: [(&str, bool); 6] = [
    ("first-reply share", false),
    ("share passed within repairs", false),
    ("share of trials not run", true),
    ("share of answered calls cut off", true),
    ("calls per accepted answer", true),
    ("seconds per accepted answer", true),
];

impl Observed {
    /// Two measurements under the same endpoint, counted as one (revision 1: the run's counts and the
    /// full measurement). The name is the later one's.
    pub fn plus(&self, other: &Observed) -> Observed {
        Observed {
            trials: self.trials + other.trials,
            not_run: self.not_run + other.not_run,
            first_passed: self.first_passed + other.first_passed,
            passed: self.passed + other.passed,
            calls: self.calls + other.calls,
            seconds: self.seconds + other.seconds,
            answered: self.answered + other.answered,
            cut_off: self.cut_off + other.cut_off,
            name: other.name.clone(),
            call_seconds: self.call_seconds.iter().chain(&other.call_seconds).copied().collect(),
        }
    }

    pub fn values(&self) -> [f64; 6] {
        let ran = f64::from(self.trials - self.not_run);
        let share = |part: u32, whole: f64| if whole > 0.0 { f64::from(part) / whole } else { 0.0 };
        let per = |total: f64| {
            if self.passed > 0 {
                total / f64::from(self.passed)
            } else {
                f64::INFINITY
            }
        };
        [
            share(self.first_passed, ran),
            share(self.passed, ran),
            share(self.not_run, f64::from(self.trials)),
            share(self.cut_off, f64::from(self.answered)),
            per(f64::from(self.calls)),
            if revision_2() { median(&self.call_seconds) } else { per(self.seconds) },
        ]
    }

    pub fn json(&self) -> Value {
        json!({
            "trials": self.trials, "not_run": self.not_run, "first_passed": self.first_passed,
            "passed": self.passed, "calls": self.calls, "seconds": (self.seconds * 1000.0).round() / 1000.0,
            "answered": self.answered, "cut_off": self.cut_off, "name": self.name,
            "call_seconds": self.call_seconds.iter().map(|s| (s * 1000.0).round() / 1000.0).collect::<Vec<_>>(),
            "values": self.values().iter().map(|v| if v.is_finite() { json!((v * 10000.0).round() / 10000.0) } else { json!("infinite") }).collect::<Vec<_>>(),
        })
    }
}

/// Tolerances for one size of measurement: for shares an absolute distance, for calls and seconds a
/// relative one.
#[derive(Clone, Debug)]
pub struct Tolerances {
    pub trials: u32,
    pub of: [f64; 6],
    pub from: usize,
}

/// The largest distance of a spread measurement from the reference, towards worse or not (the spread
/// of the unchanged endpoint is two-sided), plus one trial's worth for shares and a tenth for calls and
/// seconds.
pub fn tolerances(reference: &Observed, spread: &[Observed], trials: u32) -> Tolerances {
    let at = reference.values();
    let mut of = [0.0; 6];
    for (i, (_, _)) in MEASURES.iter().enumerate() {
        let largest = spread
            .iter()
            .map(|o| o.values()[i])
            .filter(|v| v.is_finite())
            .map(|v| if i < 4 { (v - at[i]).abs() } else { (v / at[i] - 1.0).abs() })
            .fold(0.0_f64, f64::max);
        of[i] = if i < 4 {
            largest + 1.0 / f64::from(trials)
        } else {
            largest + 0.1
        };
        if revision_2() && (i == 2 || i == 3) {
            of[i] = of[i].max(2.0 / f64::from(trials));
        }
    }
    Tolerances {
        trials,
        of,
        from: spread.len(),
    }
}

/// The measures that moved towards worse beyond their tolerance, each with its value, reference and
/// tolerance; a changed name first.
pub fn moved(reference: &Observed, now: &Observed, tol: &Tolerances) -> Vec<Value> {
    let mut out = Vec::new();
    if now.name.is_some() && now.name != reference.name {
        out.push(json!({"measure": "reported model name", "now": now.name, "reference": reference.name}));
    }
    let (at, value) = (reference.values(), now.values());
    for (i, (_, worse_up)) in MEASURES.iter().enumerate() {
        let name = measure_name(i);
        let limit = if i < 4 {
            if *worse_up { at[i] + tol.of[i] } else { at[i] - tol.of[i] }
        } else {
            at[i] * (1.0 + tol.of[i])
        };
        let breach = if *worse_up { value[i] > limit } else { value[i] < limit };
        if breach {
            let shown = |v: f64| if v.is_finite() { json!((v * 10000.0).round() / 10000.0) } else { json!("infinite") };
            out.push(json!({"measure": name, "now": shown(value[i]), "reference": shown(at[i]),
                            "tolerance": shown(tol.of[i]), "limit": shown(limit)}));
        }
    }
    out
}
