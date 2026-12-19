//! Capture one side of a reviewed observation in an already isolated source copy.
//! The caller supplies the independently selected inventory and observation inputs.
//! A mutation outcome by itself cannot establish an observed effect or authorize publication.
use crate::adapters::driver::{
    config::RunConfig,
    registry::embedded,
    run_command::{run_run, RunArgs},
    runner::KILLED,
    source::{test_files_digest, SourceSet},
    workspace::check_separate,
};
use crate::specimen_runner::sha256_hex_bytes as sha;
use serde_json::{json, Value};
use std::fs;
use std::path::Path;

/// Preserve the driver's exact JSON, including the original spelling of durations.
#[derive(Debug)]
pub struct Capture {
    artifact: String,
    digest: String,
    pub outcome: Result<u8, String>,
    open: Vec<String>,
}

impl Capture {
    pub fn artifact(&self) -> &str {
        &self.artifact
    }

    pub fn digest(&self) -> &str {
        &self.digest
    }

    /// For an observation requiring every selected fault to be killed, the driver
    /// can exit successfully with a timeout or survivor. Keep those obligations
    /// open. This says nothing about test entry, loaded artifacts or effects.
    pub fn open_kills(&self) -> &[String] {
        &self.open
    }

    /// Check identity before interpreting any values. The expected digest must come
    /// from the selected attempt, independently of the bytes being submitted.
    pub fn read(bytes: &[u8], expected: &str) -> Result<Value, String> {
        if sha(bytes) != expected {
            return Err("mutation bytes changed".into());
        }
        let v: Value = serde_json::from_slice(bytes).map_err(|e| e.to_string())?;
        if v["receipt"] != "deconvolution-run-v1" || !v["review"].is_object() {
            return Err("missing reviewed mutation receipt".into());
        }
        Ok(v)
    }
}

pub(super) fn unmet(receipt: &Value) -> Result<Vec<String>, String> {
    let rows = receipt["mutants"]
        .as_array()
        .ok_or("missing mutant outcomes")?;
    let plan = receipt["review"]["planned"]
        .as_array()
        .ok_or("missing planned mutations")?;
    let mut gaps = Vec::new();
    if let Some(reason) = receipt["void"].as_str() {
        gaps.push(reason.to_owned());
    }
    if plan.is_empty() {
        gaps.push("no selected mutation".into());
    }
    if receipt["incomplete"] != false || receipt["review"]["unexecuted"] != json!([]) {
        gaps.push("incomplete mutation run".into());
    }
    let workers = receipt["workers"].as_array().ok_or("missing workers")?;
    if workers.len() != 1
        || workers[0]["closing_baseline_passed"] != true
        || workers[0]["retried"].is_string()
    {
        gaps.push("missing stable repeat".into());
    }
    check_jobs(rows, plan, &mut gaps)?;
    Ok(gaps)
}

fn check_jobs(rows: &[Value], plan: &[Value], gaps: &mut Vec<String>) -> Result<(), String> {
    let mut by_number = std::collections::BTreeMap::new();
    for row in rows {
        let n = row["number"].as_u64().ok_or("missing mutation number")?;
        if by_number.insert(n, row).is_some() {
            return Err("duplicate mutation".into());
        }
    }
    for job in plan {
        let n = job["number"].as_u64().ok_or("missing planned number")?;
        let Some(row) = by_number.remove(&n) else {
            gaps.push(format!("mutation {n} was not run"));
            continue;
        };
        if ["site", "operator", "sha256"]
            .iter()
            .any(|k| row[*k] != job[*k])
            || !row["reused_from"].is_null()
        {
            return Err("unplanned or reused mutation".into());
        }
        if row["class"] != KILLED {
            gaps.push(format!("mutation {n} classified as {}", row["class"]));
        }
    }
    if !by_number.is_empty() {
        return Err("unexpected mutation".into());
    }
    Ok(())
}

struct Inputs {
    config: RunConfig,
    tests: String,
    pack: String,
}

impl Inputs {
    fn select(c: RunConfig) -> Result<Self, String> {
        if c.expect_snapshot.is_none() || c.test_paths.is_empty() {
            return Err("observation needs an inventory snapshot and test paths".into());
        }
        let pack = embedded(&c.language).map_err(|e| e.to_string())?;
        let source = SourceSet {
            root: c.source_root.clone(),
            files: c.files.clone(),
            test_paths: c.test_paths.clone(),
        };
        let tests = test_files_digest(&source, &c.exclusions)?.ok_or("missing test identity")?;
        if tests == sha(b"") {
            return Err("no selected test files".into());
        }
        Ok(Self {
            config: c,
            tests,
            pack: pack.digest.clone(),
        })
    }

    fn verify(&self, receipt: &Value) -> Result<(), String> {
        let c = &self.config;
        let r = &receipt["review"];
        let command = serde_json::to_vec(&c.test).map_err(|e| e.to_string())?;
        if receipt["language"] != c.language
            || receipt["pack_sha256"] != self.pack
            || receipt["config_sha256"] != sha(c.identity().as_bytes())
            || receipt["test_files_sha256"] != self.tests
            || r["snapshot"] != json!(c.expect_snapshot)
            || r["scope_sha256"] != json!(c.expect_scope)
            || r["source_files"] != json!(c.files)
            || r["functions"] != json!(c.functions)
            || r["test_paths"] != json!(c.test_paths)
            || r["test_command_sha256"] != sha(&command)
        {
            return Err("mutation inputs changed during observation".into());
        }
        c.review()?;
        Ok(())
    }
}

/// A fresh output directory and a single worker keep attempt logs separate.
/// Even a failed baseline can have an inspectable receipt with unexecuted obligations.
pub fn capture(config: &Value, directory: &Path, only: Vec<usize>) -> Result<Capture, String> {
    let mut selected: RunConfig =
        serde_json::from_value(config.clone()).map_err(|e| e.to_string())?;
    if !selected.source_root.is_absolute() {
        return Err("observation needs an absolute isolated copy".into());
    }
    selected.check()?;
    selected.language = selected.review()?.to_owned();
    let inputs = Inputs::select(selected)?;
    check_separate(&inputs.config.source_root, directory)?;
    fs::create_dir(directory).map_err(|e| format!("fresh observation directory: {e}"))?;
    let path = directory.join("config.json");
    fs::write(&path, config.to_string()).map_err(|e| e.to_string())?;
    let out = directory.join("receipt.json");
    let outcome = run_run(RunArgs {
        config: path,
        work: directory.join("work"),
        workers: Some(1),
        annotations: None,
        no_reuse: true,
        only,
        out: out.clone(),
    });
    let artifact = fs::read_to_string(out).map_err(|e| match &outcome {
        Err(reason) => reason.clone(),
        Ok(_) => format!("missing mutation evidence: {e}"),
    })?;
    let digest = sha(artifact.as_bytes());
    let receipt = Capture::read(artifact.as_bytes(), &digest)?;
    inputs.verify(&receipt)?;
    Ok(Capture {
        open: unmet(&receipt)?,
        artifact,
        digest,
        outcome,
    })
}

/// Derive each isolated copy's inventory and bind the complete source set.
pub(super) fn bind(
    config: &mut Value,
    root: &Path,
    language: &str,
    files: &[String],
) -> Result<(), String> {
    use crate::scope::discovery::inventory::{read, selection::scope_digest};
    let snapshot = read(root, None)?.snapshot;
    config["expect_scope"] = json!(scope_digest(
        &snapshot,
        language,
        &files.iter().cloned().collect()
    ));
    config["expect_snapshot"] = json!(snapshot);
    Ok(())
}
