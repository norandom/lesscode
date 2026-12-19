//! The declaration of a step: what it starts from, what it may touch, how
//! the project is tested and where the results go. Paths are relative to
//! the repository root, with forward slashes; commands run at that root.

use super::revisions::{is_ancestor, resolve};
use crate::adapters::driver::config::RunConfig;
use serde::{Deserialize, Serialize};
use serde_json::{json, Map, Value};
use std::collections::BTreeMap;
use std::path::{Component, Path};

/// A function the step leaves unprotected on purpose.
#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct OutOfReach {
    pub function: String,
    pub reason: String,
}

/// A command whose passing is evidence for one acceptance criterion.
#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Criterion {
    pub id: String,
    pub command: Vec<String>,
}

/// Where the step tooling writes inside the repository.
#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Outputs {
    pub verdict: String,
    pub evidence: String,
    pub ledger: String,
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Declaration {
    pub step: String,
    /// The identifier of the step's spec.
    pub spec: String,
    pub branch: String,
    /// Identity of a contract reviewed on the base, independent of submitted results.
    pub observer: Option<String>,
    /// The revision the step starts from.
    pub base: String,
    pub language: String,
    /// The files the step may change.
    pub scope: Vec<String>,
    #[serde(default)]
    pub test_paths: Vec<String>,
    #[serde(default)]
    pub setup: Vec<Vec<String>>,
    #[serde(default)]
    pub build: Option<Vec<String>>,
    pub test: Vec<String>,
    #[serde(default)]
    pub env: BTreeMap<String, String>,
    /// Further fields of the driver's run configuration (limits, patterns).
    #[serde(default)]
    pub run: Map<String, Value>,
    /// Per file, functions the step is about; their faults are run even
    /// when the step does not change them (a step that only adds pins).
    #[serde(default)]
    pub focus: BTreeMap<String, Vec<String>>,
    /// Maximum increase in syntax tree leaves across the scope.
    #[serde(default)]
    pub max_token_growth: usize,
    #[serde(default)]
    pub frame_spec: Option<String>,
    #[serde(default)]
    pub out_of_reach: Vec<OutOfReach>,
    #[serde(default)]
    pub criteria: Vec<Criterion>,
    pub outputs: Outputs,
}

/// The two commits of a step, as full hashes.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Revisions {
    pub base: String,
    pub step: String,
}

pub(super) fn inside(path: &str) -> bool {
    !path.is_empty()
        && !path.contains('\\')
        && Path::new(path)
            .components()
            .all(|c| matches!(c, Component::Normal(_)))
}

impl Declaration {
    pub fn read(path: &Path) -> Result<Declaration, String> {
        let bytes =
            std::fs::read(path).map_err(|e| format!("Cannot read {}: {e}", path.display()))?;
        Declaration::parse(&bytes).map_err(|e| format!("{}: {e}", path.display()))
    }

    pub fn parse(bytes: &[u8]) -> Result<Declaration, String> {
        let declaration: Declaration =
            serde_json::from_slice(bytes).map_err(|e| format!("not a step declaration: {e}"))?;
        declaration.check()?;
        Ok(declaration)
    }

    pub fn is_test_path(&self, file: &str) -> bool {
        self.test_paths.iter().any(|p| file.starts_with(p.as_str()))
    }

    fn check(&self) -> Result<(), String> {
        let named = [
            ("step", &self.step),
            ("spec", &self.spec),
            ("branch", &self.branch),
            ("base", &self.base),
        ];
        if let Some((name, _)) = named.iter().find(|(_, value)| value.trim().is_empty()) {
            return Err(format!("{name} is empty"));
        }
        if self.scope.is_empty() {
            return Err("scope is empty".into());
        }
        let outputs = [
            &self.outputs.verdict,
            &self.outputs.evidence,
            &self.outputs.ledger,
        ];
        let paths = self.scope.iter().chain(outputs).chain(&self.frame_spec);
        if let Some(bad) = paths.clone().find(|p| !inside(p)) {
            return Err(format!("{bad}: not a path inside the repository"));
        }
        if let Some(stray) = self.focus.keys().find(|f| !self.scope.contains(f)) {
            return Err(format!("focus: {stray} is not in the scope"));
        }
        if let Some(test) = self.scope.iter().find(|f| self.is_test_path(f)) {
            return Err(format!("scope: {test} lies under a test path"));
        }
        if let Some(o) = self
            .out_of_reach
            .iter()
            .find(|o| o.reason.trim().is_empty())
        {
            return Err(format!("out_of_reach: {} has no reason", o.function));
        }
        let empty = |c: &&Criterion| c.id.trim().is_empty() || c.command.is_empty();
        if let Some(c) = self.criteria.iter().find(empty) {
            return Err(format!("criteria: {:?} needs an id and a command", c.id));
        }
        // The run fields are checked as the driver checks them.
        self.run_config(Path::new("."), &BTreeMap::new())
            .map(|_| ())
    }

    /// The driver's run configuration for a copy at `source_root`, with
    /// faults limited to `functions` where any are named, as JSON.
    pub fn run_config_json(
        &self,
        source_root: &Path,
        functions: &BTreeMap<String, Vec<String>>,
    ) -> Result<Value, String> {
        let mut fields = self.run.clone();
        let own = json!({
            "language": self.language, "source_root": source_root, "files": self.scope,
            "test_paths": self.test_paths, "setup": self.setup, "build": self.build,
            "test": self.test, "env": self.env, "functions": functions,
        });
        for (key, value) in own.as_object().expect("an object") {
            if fields.insert(key.clone(), value.clone()).is_some() {
                return Err(format!("run: {key} is set by the declaration itself"));
            }
        }
        Ok(Value::Object(fields))
    }

    /// The same as a checked run configuration.
    pub fn run_config(
        &self,
        source_root: &Path,
        functions: &BTreeMap<String, Vec<String>>,
    ) -> Result<RunConfig, String> {
        let fields = self.run_config_json(source_root, functions)?;
        let config: RunConfig = serde_json::from_value(fields).map_err(|e| format!("run: {e}"))?;
        config.check().map(|()| config)
    }

    /// The commits of the base and of the step's branch; the base must be
    /// an ancestor of the step.
    pub fn revisions(&self, repo: &Path) -> Result<Revisions, String> {
        let base = resolve(repo, &self.base)?;
        let step = resolve(repo, &self.branch)?;
        if !is_ancestor(repo, &base, &step)? {
            return Err(format!(
                "base {} is not an ancestor of {}",
                self.base, self.branch
            ));
        }
        Ok(Revisions { base, step })
    }
}

/// Trusted project policy, read from the base commit only. Paths select
/// files or complete subtrees, including helpers and callers outside scope.
#[derive(Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub(super) struct Review {
    pub schema: u32,
    pub branch: String,
    pub step: String,
    pub observer: String,
    pub sources: Vec<String>,
    pub tests: Vec<String>,
    pub build_inputs: Vec<String>,
    pub observer_source: String,
    pub projection: String,
    pub tools: BTreeMap<String, String>,
    pub pairs: Vec<Pair>,
}

#[derive(Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub(super) struct Pair {
    pub component: String,
    pub location: String,
    pub language: String,
    pub crossing: bool,
    pub observations: Vec<String>,
}

pub(super) const POLICY: &str = ".kiro/observers.json";

impl Review {
    pub fn select(context: &super::context::Context) -> Result<Option<Self>, String> {
        let result = Self::from_base(&context.repo, &context.base_tree, &context.declaration)?;
        super::review_anchor::verify(context, result.as_ref())?;
        Ok(result)
    }

    pub fn from_base(
        repo: &Path,
        base: &super::trees::Tree,
        d: &Declaration,
    ) -> Result<Option<Self>, String> {
        let Some(hash) = base.get(POLICY) else {
            return Self::absent(d);
        };
        let reviews: Vec<Self> = serde_json::from_slice(&super::revisions::blob(repo, hash)?)
            .map_err(|e| format!("{POLICY}: {e}"))?;
        let mut matching = reviews.into_iter().filter(|r| r.branch == d.branch);
        let Some(review) = matching.next() else {
            return Self::absent(d);
        };
        if matching.next().is_some() || review.step != d.step {
            return Err(format!("ambiguous or mismatched step for {}", d.branch));
        }
        review.validate(d)?;
        Ok(Some(review))
    }

    fn absent(d: &Declaration) -> Result<Option<Self>, String> {
        match &d.observer {
            Some(id) => Err(format!("{POLICY}: no reviewed {id} for {}", d.branch)),
            None => Ok(None),
        }
    }

    fn validate(&self, d: &Declaration) -> Result<(), String> {
        let concrete = self.schema == 2 && self.observer == "ordered-state-v1";
        if !(self.schema == 1 || concrete) || self.observer.trim().is_empty() {
            return Err(format!("{POLICY}: unknown schema or empty observer"));
        }
        if d.observer.as_ref() != Some(&self.observer) {
            return Err(format!("{} requires observer {}", d.branch, self.observer));
        }
        self.check_inputs(d)?;
        for file in &d.scope {
            if !(concrete && self.sources.contains(file))
                && !self.pairs.iter().any(|pair| &pair.location == file)
            {
                return Err(format!("{file} has no reviewed pair"));
            }
        }
        Ok(())
    }

    fn check_inputs(&self, d: &Declaration) -> Result<(), String> {
        if self.build_inputs.is_empty() || self.tools.is_empty() || d.test_paths.is_empty() {
            return Err("review requires build inputs, tools and tests".into());
        }
        if self.tests != d.test_paths {
            return Err("test paths differ from the review".into());
        }
        if self.tools.iter().any(|(k, v)| k.is_empty() || v.is_empty()) {
            return Err("missing tool identity".into());
        }
        for file in &d.scope {
            if !self.sources.iter().any(|p| Path::new(file).starts_with(p)) {
                return Err(format!("{file} outside reviewed sources"));
            }
        }
        Ok(())
    }
}
