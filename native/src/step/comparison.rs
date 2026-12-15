//! A comparison arm owns one committed observer build. Concrete execution
//! remains available when the decision model is incomplete.
mod build;
mod capture;
mod domain;
mod replay;
pub use domain::{reviewed_cases, Case};
pub use replay::{enumerate, Enumeration, Replay};

use super::revisions;
use crate::adapters::rust::threshold::effects::{self, Record};
use crate::receipt::sha256_hex;
use serde::Serialize;
use std::collections::BTreeMap;
use std::fs;
use std::hash::{BuildHasher, RandomState};
use std::os::unix::fs::DirBuilderExt;
use std::path::{Path, PathBuf};
use std::sync::mpsc;
use std::time::{Duration, Instant};

const LIMIT: Duration = Duration::from_secs(600);

#[derive(Debug)]
pub enum Failure {
    Input(String),
    Tool(String),
    Project(String),
    Process(String),
    Timeout,
    Unstable {
        index: usize,
    },
    Substitution(String),
    Replay {
        index: usize,
        output: std::process::Output,
    },
    Malformed {
        index: usize,
        reason: String,
        output: std::process::Output,
    },
}

impl std::fmt::Display for Failure {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "trial observer: {self:?}")
    }
}

impl From<std::io::Error> for Failure {
    fn from(e: std::io::Error) -> Self {
        Self::Process(e.to_string())
    }
}

fn remaining(deadline: Instant) -> Result<Duration, Failure> {
    deadline
        .checked_duration_since(Instant::now())
        .ok_or(Failure::Timeout)
}

type Digests = BTreeMap<&'static str, String>;

#[derive(Debug, Serialize, PartialEq, Eq)]
pub struct BuildIdentity {
    pub revision: String,
    pub inputs: Digests,
    pub observer: &'static str,
    pub rustc: String,
    pub cargo: String,
    pub flags: &'static [&'static str],
    pub dependencies: BTreeMap<String, String>,
    pub executable_sha256: String,
}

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
    executable: capture::Image,
    deadline: Instant,
}

impl Arm {
    /// Resolve once before copying Git blobs. The same deadline covers Git,
    /// compiler probes, the locked build, observations and any fresh replays.
    pub fn build(repo: &Path, revision: &str) -> Result<Self, Failure> {
        let deadline = Instant::now() + LIMIT;
        let (repo, revision) = (repo.to_owned(), revision.to_owned());
        let (tx, rx) = mpsc::channel();
        std::thread::Builder::new().spawn(move || {
            let _ = tx.send(Self::prepare(&repo, &revision, deadline));
        })?;
        rx.recv_timeout(remaining(deadline)?).map_err(|e| match e {
            mpsc::RecvTimeoutError::Timeout => Failure::Timeout,
            mpsc::RecvTimeoutError::Disconnected => Failure::Process("build worker stopped".into()),
        })?
    }

    fn prepare(repo: &Path, revision: &str, deadline: Instant) -> Result<Self, Failure> {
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
        let inputs = effects::build_inputs(&source).map_err(Failure::Input)?;
        let (identity, executable) = build::compile(&scratch.0, revision, inputs, deadline)?;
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
