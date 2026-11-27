//! The report set: one file that holds several refactorings with their metrics at both revisions.
//!
//! Governed by `.kiro/specs/report-set/design.md` (`dashboard::set`, as amended 2026-11-27, and the
//! data model "The report set (version 1)"). This module owns the set's types and its format
//! version. `read` (in `set_read`) takes a set strictly and names the part it refuses; the run
//! inside each step is kept as the tool wrote it, as `step reports` reads runs, and is only checked
//! to be a run. The overall results of the groups are not stored: the page computes them from the
//! metric rows (D12).

use std::collections::BTreeMap;
use std::fmt;

use serde::{Deserialize, Serialize};
use serde_json::Value;

use super::snapshot::Tool;
use super::vocabulary::Term;

pub use super::set_read::{check, read};

/// The version of the set's format. A reader takes no newer one.
pub const FORMAT: u32 = 1;
/// What a set says it is.
pub const KIND: &str = "lesscode report set";
/// The three groups of dimensions, in the order the page shows them.
pub const GROUPS: [&str; 3] = ["simplicity", "safety", "cost"];
/// The dimensions of the three groups, in the order the page shows them.
pub const DIMENSIONS: [&str; 6] = [
    "mutable-state",
    "function-complexity",
    "call-graph",
    "behaviour-preservation",
    "test-strength",
    "size",
];
/// The verdicts of the endpoint check (Requirement 13). The second makes a step's results not valid.
pub const ENDPOINT: [&str; 2] = [
    "endpoint as at the reference",
    "endpoint lowered the process",
];

#[derive(Debug, Clone, PartialEq, Serialize)]
pub struct ReportSet {
    pub schema: u32,
    pub kind: String,
    /// The tool that wrote the set.
    pub tool: Tool,
    /// The end of the newest input's run.
    pub as_of: Option<String>,
    /// From the notes file; `None` is printed as "not stated".
    pub author: Option<String>,
    /// The terms the set uses.
    pub vocabulary: Carried,
    pub inputs: Vec<Input>,
    pub projects: Vec<Project>,
    /// About the set as a whole.
    pub notes: Vec<Note>,
    /// In the order the inputs were named.
    pub steps: Vec<Step>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Carried {
    pub file: String,
    pub sha256: String,
    pub terms: BTreeMap<String, Term>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Input {
    pub name: String,
    pub sha256: String,
    pub kind: InputKind,
    pub ended: Option<String>,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum InputKind {
    #[serde(rename = "report")]
    Report,
    #[serde(rename = "step file")]
    StepFile,
    #[serde(rename = "notes")]
    Notes,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Project {
    pub id: String,
    /// `None` for a project shown by counts only.
    pub name: Option<String>,
    pub counts_only: bool,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Note {
    pub text: String,
    pub by: Option<String>,
}

#[derive(Debug, Clone, PartialEq, Serialize)]
pub struct Step {
    /// "1", "2", …
    pub id: String,
    /// The id of an entry of `projects`.
    pub project: String,
    pub title: String,
    /// False where the step was stated in a step file and not judged in this set.
    pub judged: bool,
    /// Where a step file's outcome is from, e.g. a verdict file.
    pub outcome_from: Option<String>,
    pub notes: Vec<Note>,
    pub code: Code,
    pub metrics: Vec<MetricRow>,
    /// `None`: no model's output went in (D13).
    pub model: Option<ModelUse>,
    /// The run as the tool wrote it, cut down to what a set keeps; its `report.lenses` are empty.
    pub run: Value,
}

#[derive(Debug, Clone, Default, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Code {
    pub repository: Option<String>,
    pub branch: Option<String>,
    pub before: Option<String>,
    pub after: Option<String>,
    pub uncommitted: Option<bool>,
    /// Repository and branch removed for a project shown by counts only (3.7).
    pub withheld: bool,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct MetricRow {
    /// A term id under a group.
    pub dimension: String,
    /// A term id under `dimension`; `None` for a custom metric or a dimension not measured.
    pub metric: Option<String>,
    pub custom: Option<Custom>,
    pub detail: Option<String>,
    /// Numbers, or a value of the metric's term.
    pub before: Option<Value>,
    pub after: Option<Value>,
    /// A value of `expected-change`.
    pub expected: Option<String>,
    /// A value of `metric-result`.
    pub result: String,
    /// A value of `evidence-source`; `None` where not measured.
    pub evidence: Option<String>,
    /// The command that measured it.
    pub source: Option<String>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Custom {
    pub label: String,
    pub definition: String,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ModelUse {
    pub check: Option<EndpointCheck>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct EndpointCheck {
    pub verdict: String,
    pub compared: Vec<Compared>,
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Compared {
    pub measure: String,
    pub reference: f64,
    pub now: f64,
    pub tolerance: f64,
}

/// Why a file is not taken as a set: the part, and what is wrong with it.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Refused {
    Part { part: String, why: String },
}

impl fmt::Display for Refused {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        let Refused::Part { part, why } = self;
        write!(f, "{part}: {why}")
    }
}

impl std::error::Error for Refused {}

/// The set as text: the same bytes for the same set.
pub fn write(set: &ReportSet) -> Result<String, String> {
    serde_json::to_string_pretty(set)
        .map(|text| text + "\n")
        .map_err(|e| e.to_string())
}
