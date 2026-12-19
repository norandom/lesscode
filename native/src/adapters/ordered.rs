//! An operator-reviewed worker reports concrete facts. The native adapter
//! checks the invocation sequence against the runner, never a submitted verdict.
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::collections::BTreeSet;

#[derive(Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub(crate) struct Contract {
    pub declaration_sha256: String,
    pub source: String,
    pub test: String,
    pub entry: String,
    pub provider: String,
    pub input: Value,
    pub initial: Value,
    pub states: Vec<Value>,
    pub mutant_states: Option<Vec<Value>>,
    pub assumptions: Vec<String>,
    pub mutation: usize,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub call_line: Option<usize>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub crossing: Option<Import>,
    pub regression_sha256: Option<String>,
}

/// One independently reviewed JS launcher and prebuilt TS handler.
/// A tuple binds both transformations together. Never accept a mix of rows.
#[derive(Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub(crate) struct Import {
    pub node: String,
    pub probe: String,
    pub request: String,
    pub artifacts: [[String; 4]; 2],
    pub inputs: Vec<Vec<String>>,
}

// Require tagged strings for non-integral values and language-specific sentinels.
pub(crate) fn exact(v: &Value) -> bool {
    match v {
        Value::Array(a) => a.iter().all(exact),
        Value::Object(o) => o.values().all(exact),
        Value::Number(n) => n.is_i64(),
        _ => true,
    }
}

impl Contract {
    pub fn valid(&self) -> bool {
        !self.entry.trim().is_empty()
            && !self.provider.trim().is_empty()
            && !self.states.is_empty()
            && self
                .mutant_states
                .as_ref()
                .is_none_or(|a| !a.is_empty() && a.iter().all(exact))
            && self
                .call_line
                .is_none_or(|line| line > 0 && self.crossing.is_none())
            && self.mutation > 0
            && !self.assumptions.is_empty()
            && self.assumptions.iter().all(|a| !a.trim().is_empty())
            && exact(&self.input)
            && exact(&self.initial)
            && self.states.iter().all(exact)
    }
}

#[derive(Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub(crate) struct Invocation {
    pub attempt: String,
    pub worker: String,
    pub entry: String,
    pub test: (String, String),
    pub loaded: (String, String),
    pub provider: String,
    pub input: Value,
    pub initial: Value,
    pub states: Vec<Value>,
    pub exit: i32,
}

pub(crate) struct Selection<'a> {
    pub contract: &'a Contract,
    pub attempt: &'a str,
    pub source_hash: &'a str,
    pub test_hash: &'a str,
}

impl Selection<'_> {
    fn check(&self, row: &Invocation, hash: &str, status: i64) -> Result<(), String> {
        let c = self.contract;
        if row.attempt != self.attempt || row.worker.trim().is_empty() {
            return Err("unidentified worker or foreign attempt".into());
        }
        if row.entry != c.entry || row.test.0 != c.test || row.test.1 != self.test_hash {
            return Err("wrong test entry or test identity".into());
        }
        if row.loaded.0 != c.source || row.loaded.1 != hash || row.provider != c.provider {
            return Err("wrong loaded artifact or provider".into());
        }
        if row.input != c.input || row.initial != c.initial || i64::from(row.exit) != status {
            return Err("unexpected input, initial state or exit".into());
        }
        let shape = match &c.mutant_states {
            Some(expected) if hash != self.source_hash => expected == &row.states,
            _ => row.states.len() == c.states.len(),
        };
        if !shape || !row.states.iter().all(exact) {
            return Err("missing or unsupported ordered state".into());
        }
        Ok(())
    }

    /// The one-worker run has opening, planted and closing tests. A failing
    /// opening test may be retried by the driver. Require two matching
    /// observed failures before using them as a difference.
    pub fn compare(&self, receipt: &Value, calls: &[Invocation]) -> Result<Option<usize>, String> {
        let review = &receipt["review"];
        let plan = review["planned"].as_array().ok_or("missing mutation")?;
        if plan.len() != 1
            || plan[0]["number"] != self.contract.mutation
            || plan[0]["site"]["file"] != self.contract.source
            || receipt["source_files_sha256"][&self.contract.source] != self.source_hash
        {
            return Err("different source or mutation selection".into());
        }
        let mut ids = BTreeSet::new();
        if calls.iter().any(|r| !ids.insert(&r.worker)) {
            return Err("repeated worker invocation".into());
        }
        let (first, last) = match calls {
            [first, mutant, last] if receipt["void"].is_null() => {
                let m = &receipt["mutants"][0];
                let hash = plan[0]["sha256"]
                    .as_str()
                    .ok_or("missing mutant identity")?;
                self.check(
                    mutant,
                    hash,
                    m["exit_code"].as_i64().ok_or("missing mutation exit")?,
                )?;
                self.check(first, self.source_hash, 0)?;
                self.check(last, self.source_hash, 0)?;
                (first, last)
            }
            [first, last]
                if receipt["void"].is_string()
                    && first.exit != 0
                    && review["unexecuted"][0] == self.contract.mutation =>
            {
                self.check(first, self.source_hash, first.exit.into())?;
                self.check(last, self.source_hash, first.exit.into())?;
                (first, last)
            }
            _ => return Err("missing or unexpected worker invocations".into()),
        };
        if first.states != last.states {
            return Err("unstable repeated observations".into());
        }
        Ok(first
            .states
            .iter()
            .zip(&self.contract.states)
            .position(|(a, b)| a != b))
    }
}
