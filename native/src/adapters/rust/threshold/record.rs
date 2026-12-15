//! Wire order of one trial-counts-v1 result. No threshold evaluation here.
use serde::{Deserialize, Serialize};

pub const VERSION: &str = "trial-counts-v1";
pub const OBSERVATIONS: [&str; 10] = [
    "requests",
    "judgments",
    "counts",
    "stop",
    "verdict",
    "explanation",
    "text",
    "json",
    "exit",
    "stderr",
];

#[derive(Debug, PartialEq, Serialize)]
pub struct Record {
    pub(super) observer: &'static str,
    pub(super) output: Output,
    pub stderr: Vec<u8>,
}

#[derive(Debug, PartialEq, Serialize, Deserialize)]
#[serde(untagged)]
pub(super) enum Output {
    Direct(Report),
    // Both event streams and the original Counts debug string are observable.
    Script(Vec<Request>, Vec<(String, String)>, String, Report),
}

#[derive(Debug, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub(super) struct Request {
    pub(super) purpose: String,
    pub(super) system: String,
    pub(super) user: String,
    pub(super) max_output_tokens: u32,
    // These are required nulls for the reviewed two-task script.
    pub(super) temperature: (),
    pub(super) structure: (),
}

// Debug verdict (including explanation), words, exit, ordered lines and JSON.
pub(super) type Report = (String, String, u8, Vec<String>, Presentation);

#[derive(Debug, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub(super) struct Presentation {
    pub(super) task_set: String,
    pub(super) check: String,
    pub(super) model: String,
    pub(super) host: String,
    pub(super) quick: bool,
    pub(super) repairs: usize,
    pub(super) trials: u32,
    pub(super) not_run: u32,
    pub(super) first_passed: u32,
    pub(super) passed: u32,
    pub(super) calls: u32,
    pub(super) output_tokens: u64,
    pub(super) seconds: Seconds,
    pub(super) verdict: String,
    #[serde(deserialize_with = "Option::deserialize")]
    pub(super) why: Option<String>,
}

impl Record {
    pub fn decode(stdout: &[u8], stderr: &[u8]) -> Result<Self, String> {
        let invalid = |e| format!("{VERSION} record: {e}");
        let output: Output = serde_json::from_slice(stdout).map_err(invalid)?;
        // Serde also accepts positional arrays for structs. The observer
        // requires objects and distinguishes integer JSON from floating point.
        let original: serde_json::Value = serde_json::from_slice(stdout).map_err(invalid)?;
        if serde_json::to_value(&output).map_err(invalid)? != original {
            return Err(format!("{VERSION} record shape changed"));
        }
        Ok(Self {
            observer: VERSION,
            output,
            stderr: stderr.to_vec(),
        })
    }

    /// The script makes exactly one request per attempted trial, even on failure.
    pub fn stop(&self) -> Option<usize> {
        match &self.output {
            Output::Script(requests, ..) => Some(requests.len()),
            Output::Direct(_) => None,
        }
    }
}

// The JSON report distinguishes negative zero from positive zero.
#[derive(Debug, Serialize, Deserialize)]
#[serde(transparent)]
pub(super) struct Seconds(pub(super) f64);

impl PartialEq for Seconds {
    fn eq(&self, other: &Self) -> bool {
        self.0.to_bits() == other.0.to_bits()
    }
}

#[cfg(all(target_os = "linux", target_arch = "x86_64"))]
impl Record {
    fn offset<T: PartialEq>(left: &[T], right: &[T]) -> Option<usize> {
        left.iter()
            .zip(right)
            .position(|(a, b)| a != b)
            .or_else(|| (left.len() != right.len()).then_some(left.len().min(right.len())))
    }

    /// Locate the first unequal observation in the reviewed streams. Event
    /// offsets are zero-based in the named stream. A shorter request prefix
    /// identifies a different stop, including an immediate stop.
    pub(crate) fn difference(&self, other: &Self) -> Option<(&'static str, Option<usize>)> {
        let (a, b) = match (&self.output, &other.output) {
            (Output::Direct(a), Output::Direct(b)) => (a, b),
            (Output::Script(ra, ja, ca, a), Output::Script(rb, jb, cb, b)) => {
                if let Some(i) = Self::offset(ra, rb) {
                    let stream = if i == ra.len().min(rb.len()) {
                        "stop"
                    } else {
                        "requests"
                    };
                    return Some((stream, Some(i)));
                }
                if let Some(i) = Self::offset(ja, jb) {
                    return Some(("judgments", Some(i)));
                }
                if ca != cb {
                    return Some(("counts", None));
                }
                (a, b)
            }
            _ => return Some(("stop", None)),
        };
        Self::report_difference(a, b)
            .or_else(|| (self.stderr != other.stderr).then_some(("stderr", None)))
    }

    /// A smaller input must reproduce each side of the same transition.
    /// Ignore unrelated report fields, such as the counts that were reduced.
    pub(crate) fn same_observation(&self, other: &Self, field: &str, event: Option<usize>) -> bool {
        let (a, b) = match (&self.output, &other.output) {
            (Output::Direct(a), Output::Direct(b)) => (a, b),
            (Output::Script(ra, ja, ca, a), Output::Script(rb, jb, cb, b)) => match field {
                "requests" => return event.map(|i| ra.get(i)) == event.map(|i| rb.get(i)),
                "judgments" => return event.map(|i| ja.get(i)) == event.map(|i| jb.get(i)),
                "counts" => return ca == cb,
                "stop" => return ra.len() == rb.len(),
                _ => (a, b),
            },
            _ => return false,
        };
        if field == "stderr" {
            return self.stderr == other.stderr;
        }
        Self::same_report_value(a, b, field, event)
    }

    fn same_report_value(a: &Report, b: &Report, field: &str, event: Option<usize>) -> bool {
        match field {
            "verdict" => a.0 == b.0 && a.1 == b.1,
            "explanation" => a.4.why == b.4.why,
            "text" => event.map(|i| a.3.get(i)) == event.map(|i| b.3.get(i)),
            "json" => a.4 == b.4,
            "exit" => a.2 == b.2,
            _ => false,
        }
    }

    fn report_difference(a: &Report, b: &Report) -> Option<(&'static str, Option<usize>)> {
        let field = if a.1 != b.1 {
            "verdict"
        } else if a.4.why != b.4.why {
            "explanation"
        } else if a.0 != b.0 {
            "verdict"
        } else if let Some(i) = Self::offset(&a.3, &b.3) {
            return Some(("text", Some(i)));
        } else if a.4 != b.4 {
            "json"
        } else if a.2 != b.2 {
            "exit"
        } else {
            return None;
        };
        Some((field, None))
    }
}
