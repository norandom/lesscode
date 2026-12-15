//! Rust runtime adapter implementation and profile module (`rust-nextest-v1` profile).
//!
//! Governed by:
//! - `.kiro/specs/rust-deconvolution-unification/design.md`
//! - `native/src/adapter_traits.rs`

use crate::adapter_traits::{
    AdverseMutantGenerator, AnalysisRequest, AnalysisResult, MutationBatch, MutationRequest,
    RunRequest, RunResult, SpecimenTraceRunner,
};
use crate::adapters::driver::contract;
use crate::specimen_runner::NativeSpecimenRunner;

pub mod threshold;

/// Main Rust language adapter answering the adapter traits; analysis and mutation come from the driver.
pub struct RustAdapter {
    pub runner: NativeSpecimenRunner,
    pub profile_id: String,
}

impl RustAdapter {
    pub fn new() -> Self {
        Self {
            runner: NativeSpecimenRunner::new(),
            profile_id: "rust-nextest-v1".into(),
        }
    }
}

impl Default for RustAdapter {
    fn default() -> Self {
        Self::new()
    }
}

impl crate::adapter_traits::StateFrameAnalyzer for RustAdapter {
    fn analyze(&self, request: &AnalysisRequest) -> AnalysisResult {
        contract::analyze("rust", request)
    }
}

impl AdverseMutantGenerator for RustAdapter {
    fn generate(&self, request: &MutationRequest) -> MutationBatch {
        contract::generate("rust", request)
    }
}

impl SpecimenTraceRunner for RustAdapter {
    fn run(&self, request: &RunRequest) -> RunResult {
        let mut isolated_request = request.clone();
        if !isolated_request
            .env
            .iter()
            .any(|(k, _)| k == "CARGO_TARGET_DIR")
        {
            let target_dir = if let Some(ref cwd) = isolated_request.cwd {
                std::path::Path::new(cwd)
                    .join("target")
                    .join("isolated-specimen")
            } else {
                std::env::temp_dir().join(format!("lc-cargo-target-{}", std::process::id()))
            };
            isolated_request.env.push((
                "CARGO_TARGET_DIR".into(),
                target_dir.to_string_lossy().to_string(),
            ));
        }
        self.runner.run(&isolated_request)
    }
}

/// Only this reviewed finite contract is available for threshold planning.
/// Coverage still requires the source model and a verified effect boundary.
pub(crate) mod trial_thresholds {
    pub(crate) use super::threshold::effects;
    #[cfg(all(target_os = "linux", target_arch = "x86_64"))]
    pub(crate) use super::threshold::observer;
    use effects::{OBSERVATIONS, SOURCES};
    use serde_json::{json, Value};
    use std::path::Path;

    pub const LANGUAGE: &str = "rust";
    pub const ID: &str = "rust-trial-thresholds-v1";

    fn reviewed_pairs(review: &Value) -> Result<(), String> {
        let pairs = review["pairs"].as_array().ok_or("missing reviewed pairs")?;
        for file in SOURCES {
            let expected = json!({
                "component":"trial", "location":file, "language":LANGUAGE,
                "crossing":false, "observations":OBSERVATIONS
            });
            if !pairs.contains(&expected) {
                return Err(format!(
                    "{file}: missing reviewed trial pair or observations {OBSERVATIONS:?}"
                ));
            }
        }
        if pairs.len() != SOURCES.len() {
            return Err("unreviewed or duplicate trial pair".into());
        }
        Ok(())
    }

    fn execution(run: &Value) -> Result<(), String> {
        let mut focus = json!({});
        for file in SOURCES {
            focus[file] = json!([]);
        }
        focus["src/measure.rs"] = json!(["above", "at_least", "verdict", "measure"]);
        let expected = json!({
            "language":LANGUAGE, "source_root":"source", "files":SOURCES, "functions":focus,
            "test_paths":["tests/"], "setup":[], "build":null, "env":{},
            "test":["cargo","nextest","run","--locked","--test","measure"],
            "invalid_output_patterns":["could not compile"], "runner_evidence_patterns":["Summary ["],
            "timeout_floor_s":60, "timeout_ceiling_s":240, "workers":1
        });
        if run != &expected {
            let key = expected
                .as_object()
                .unwrap()
                .iter()
                .find(|(k, v)| run[*k] != **v);
            return Err(format!(
                "unreviewed trial execution input: {}",
                key.map_or("extra field", |(k, _)| k)
            ));
        }
        Ok(())
    }

    /// Only the reviewed execution and complete set of observations can use this model.
    pub fn eligibility(root: &Path, baseline: &Value) -> Result<Value, String> {
        let review = &baseline["review"];
        let field = |key: &str| review[key].as_str().unwrap_or_default();
        let coverage = effects::validate(
            root,
            field("observer"),
            field("observer_source"),
            field("projection"),
        )?;
        if review["sources"] != json!(["src"])
            || review["build_inputs"] != json!(["Cargo.toml", "Cargo.lock"])
            || review["tools"] != json!({"rustc":"1.98.1","cargo-nextest":"0.9.143"})
        {
            return Err("unreviewed trial sources, build inputs or tools".into());
        }
        reviewed_pairs(review)?;
        if baseline["workers"] != 1 {
            return Err("unreviewed trial worker count".into());
        }
        execution(&baseline["run"])?;
        Ok(json!(coverage))
    }

    pub fn domain() -> serde_json::Value {
        serde_json::json!({
            "cases":4109, "count_tuples":3962, "trials":[0,1,2,3,4,5,6,20],
            "modes":["full","quick"], "high_product_cases":20,
            "histories":127, "max_calls":6, "initial_requests":0,
            "events":["immediate pass","immediate failure"],
            "zero_trials":"library only, invalid at CLI",
            "excluded":["impossible counts","transport errors","in-call repairs"]
        })
    }
}
