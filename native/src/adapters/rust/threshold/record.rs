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
    observer: &'static str,
    output: Output,
    pub stderr: Vec<u8>,
}

#[derive(Debug, PartialEq, Serialize, Deserialize)]
#[serde(untagged)]
enum Output {
    Direct(Report),
    // Both event streams and the original Counts debug string are observable.
    Script(Vec<Request>, Vec<(String, String)>, String, Report),
}

#[derive(Debug, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
struct Request {
    purpose: String,
    system: String,
    user: String,
    max_output_tokens: u32,
    // These are required nulls for the reviewed two-task script.
    temperature: (),
    structure: (),
}

// Debug verdict (including explanation), words, exit, ordered lines and JSON.
type Report = (String, String, u8, Vec<String>, Presentation);

#[derive(Debug, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
struct Presentation {
    task_set: String,
    check: String,
    model: String,
    host: String,
    quick: bool,
    repairs: usize,
    trials: u32,
    not_run: u32,
    first_passed: u32,
    passed: u32,
    calls: u32,
    output_tokens: u64,
    seconds: f64,
    verdict: String,
    #[serde(deserialize_with = "Option::deserialize")]
    why: Option<String>,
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
