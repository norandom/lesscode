//! A comparison arm owns one committed observer build. Concrete execution
//! remains available when the decision model is incomplete.
#[path = "comparison_calibration.rs"]
mod calibration;
#[path = "comparison_domain.rs"]
mod domain;
#[path = "comparison_replay.rs"]
mod replay;
#[path = "comparison_solver.rs"]
mod solver;
pub use calibration::{calibrate, Calibration, Divergence, Validation};
pub use domain::{reviewed_cases, Case};
pub use replay::{enumerate, Enumeration, Replay};
pub use solver::{Outcome, Solution, Witness};

use super::revisions;
use crate::adapters::trial_thresholds::{effects, observer};
use crate::receipt::sha256_hex;
use effects::Record;
use observer::remaining;
pub use observer::{BuildIdentity, Failure};
use serde_json::{json, Value};
use std::fs;
use std::hash::{BuildHasher, RandomState};
use std::os::unix::fs::DirBuilderExt;
use std::path::{Path, PathBuf};
use std::sync::mpsc;
use std::time::{Duration, Instant};

const LIMIT: Duration = Duration::from_secs(600);

#[derive(Debug)]
struct Scratch(PathBuf);

impl Scratch {
    fn create() -> Result<Self, Failure> {
        let home = std::env::home_dir().ok_or_else(|| Failure::Tool("missing home".into()))?;
        let cache = home.join(".cache/lesscode");
        fs::create_dir_all(&cache)?;
        let n = RandomState::new().hash_one(std::time::SystemTime::now());
        let path = cache
            .canonicalize()?
            .join(format!("observer-{}-{n}", std::process::id()));
        fs::DirBuilder::new().mode(0o700).create(&path)?;
        Ok(Self(path))
    }
}

impl Drop for Scratch {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.0);
    }
}

#[derive(Debug)]
pub struct Arm {
    _scratch: Scratch,
    source: PathBuf,
    identity: BuildIdentity,
    executable: observer::Image,
    deadline: Instant,
}

impl Arm {
    /// Resolve once before copying Git blobs. The same deadline covers Git,
    /// compiler probes, the locked build, observations and any fresh replays.
    pub fn build(repo: &Path, revision: &str) -> Result<Self, Failure> {
        Self::build_variant(repo, revision, None)
    }

    fn build_variant(repo: &Path, revision: &str, control: Option<bool>) -> Result<Self, Failure> {
        let deadline = Instant::now() + LIMIT;
        let (repo, revision) = (repo.to_owned(), revision.to_owned());
        let (tx, rx) = mpsc::channel();
        std::thread::Builder::new().spawn(move || {
            let _ = tx.send(Self::prepare(&repo, &revision, deadline, control));
        })?;
        rx.recv_timeout(remaining(deadline)?).map_err(|e| match e {
            mpsc::RecvTimeoutError::Timeout => Failure::Timeout,
            mpsc::RecvTimeoutError::Disconnected => Failure::Process("build worker stopped".into()),
        })?
    }

    fn prepare(
        repo: &Path,
        revision: &str,
        deadline: Instant,
        control: Option<bool>,
    ) -> Result<Self, Failure> {
        let scratch = Scratch::create()?;
        let source = scratch.0.join("source");
        let revision = revisions::resolve(repo, revision).map_err(Failure::Input)?;
        let copied = revisions::copy_tree(repo, &revision, "", &source).map_err(Failure::Input)?;
        if !copied.skipped.is_empty() {
            return Err(Failure::Input(format!(
                "non-regular entries: {:?}",
                copied.skipped
            )));
        }
        if let Some(equivalent) = control {
            observer::challenge(&source, equivalent)?;
        }
        let inputs = effects::build_inputs(&source).map_err(Failure::Input)?;
        let (identity, executable) = observer::compile(&scratch.0, revision, inputs, deadline)?;
        let arm = Self {
            _scratch: scratch,
            source,
            identity,
            executable,
            deadline,
        };
        arm.verify()?;
        Ok(arm)
    }

    pub fn source(&self) -> &Path {
        &self.source
    }

    pub fn identity(&self) -> &BuildIdentity {
        &self.identity
    }

    /// Validate the retained source when lowering after other arms have run.
    /// Execution still requires the image check and the original arm deadline.
    pub fn verify_source(&self) -> Result<(), Failure> {
        if effects::build_inputs(&self.source).map_err(Failure::Input)? != self.identity.inputs {
            return Err(Failure::Input("committed observer inputs changed".into()));
        }
        Ok(())
    }

    pub fn verify(&self) -> Result<(), Failure> {
        remaining(self.deadline)?;
        self.verify_source()?;
        let bytes = self.executable.read_back()?;
        if sha256_hex(&bytes) != self.identity.executable_sha256 {
            return Err(Failure::Substitution("observer bytes changed".into()));
        }
        remaining(self.deadline)?;
        Ok(())
    }

    /// One fresh process per input keeps stderr attributable even when an
    /// unsupported edit introduces diagnostics on only some paths.
    pub fn capture(&self, inputs: &[Vec<u32>]) -> Result<Vec<Record>, Failure> {
        self.verify()?;
        let mut records = Vec::new();
        for (index, input) in inputs.iter().enumerate() {
            let record = self.executable.observe(index, input, self.deadline)?;
            records.push(record);
        }
        self.verify()?;
        Ok(records)
    }
}

fn replay_inputs(difference: &Value, proposal: Option<&str>) -> Result<Vec<Vec<u32>>, String> {
    let cases = reviewed_cases().map_err(|e| e.to_string())?;
    let case = difference["index"]
        .as_u64()
        .and_then(|i| cases.get(i as usize))
        .filter(|case| json!(case) == difference["case"])
        .ok_or("witness outside reviewed domain")?;
    let input = case.input();
    let mut inputs = vec![input.to_vec()];
    if let Some(text) = proposal {
        let smaller: Vec<u32> = serde_json::from_str(text).map_err(|e| e.to_string())?;
        if smaller.len() != input.len()
            || smaller[0] != input[0]
            || smaller.as_slice() >= input
            || !cases.iter().any(|c| c.input() == smaller)
        {
            return Err(
                "minimized case must preserve the initial state, domain and trial count".into(),
            );
        }
        inputs.push(smaller);
    }
    Ok(inputs)
}

pub(super) fn reproduce(
    repo: &Path,
    base: &str,
    candidate: &str,
    difference: &Value,
    proposal: Option<&str>,
) -> Result<Value, String> {
    let inputs = replay_inputs(difference, proposal)?;
    let capture = |rev| {
        Arm::build(repo, rev)
            .and_then(|arm| arm.capture(&inputs))
            .map_err(|e| e.to_string())
    };
    let original = capture(base)?;
    let changed = capture(candidate)?;
    if json!(original[0]) != difference["original"] || json!(changed[0]) != difference["candidate"]
    {
        return Err("original witness did not reproduce".into());
    }
    for (a, b) in original.iter().zip(&changed) {
        let (field, event) = a.difference(b).ok_or("replay did not diverge")?;
        if field != difference["observation"]
            || json!(event) != difference["event"]
            || !a.same_observation(&original[0], field, event)
            || !b.same_observation(&changed[0], field, event)
        {
            return Err("replay changed the first divergence".into());
        }
    }
    Ok(json!({"input":inputs[0],"minimized":inputs.get(1),"original":original,"candidate":changed}))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn minimization_keeps_the_reviewed_schedule_and_start() {
        let cases = reviewed_cases().unwrap();
        let witness = |input: &[u32]| {
            let i = cases.iter().position(|c| c.input() == input).unwrap();
            json!({"index":i,"case":cases[i]})
        };
        let mut script = witness(&[5, 30]);
        assert_eq!(
            replay_inputs(&script, Some("[5,6]")).unwrap(),
            [vec![5, 30], vec![5, 6]]
        );
        for word in ["[3,6]", "[5,30]", "[5,32]", "[5,0,0,0,0]", "[]"] {
            assert!(replay_inputs(&script, Some(word)).is_err());
        }
        script["case"]["Script"]["initial_requests"] = json!(1);
        assert!(replay_inputs(&script, None).is_err());
        let counts = witness(&[2, 0, 1, 1, 0]);
        for word in ["[1,0,1,1,0]", "[2,0,1,0,0]"] {
            assert!(replay_inputs(&counts, Some(word)).is_err());
        }
        assert!(replay_inputs(&counts, Some("[2,0,0,1,0]")).is_ok());
    }
}
