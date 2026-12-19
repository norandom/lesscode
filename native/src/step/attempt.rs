//! Workflow state lives in Git's private directory, independent of check
//! outputs and disposable work copies. Only this writer changes the selection.
use super::check::CheckArgs;
use super::context::Context;
use super::declaration::Review;
use super::verdict::{ACCEPTED, REFUSED};
use crate::specimen_runner::sha256_hex_bytes;
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::fs::{self, File};
use std::hash::{BuildHasher, RandomState};
use std::io::{self, ErrorKind, Write};
use std::path::{Component, Path, PathBuf};

#[path = "concrete.rs"]
pub(super) mod concrete;
#[path = "evidence.rs"]
pub(super) mod evidence;
#[path = "manifest.rs"]
mod manifest;

#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
struct Expected {
    run: String,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    checked_on: Option<String>,
    step: Option<String>,
    candidate: Option<String>,
    plan_sha256: Option<String>,
    prior_refusal: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    handoff: Option<Value>,
    #[serde(flatten)]
    status: Status,
}

impl Expected {
    fn require_current(&self, dir: &Path) -> io::Result<()> {
        let bytes = fs::read(dir.join("expected.json"))?;
        if serde_json::from_slice::<Self>(&bytes)? != *self {
            return Err(io::Error::other("attempt selection changed"));
        }
        Ok(())
    }
}

#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, Eq)]
#[serde(tag = "status", rename_all = "snake_case", deny_unknown_fields)]
enum Status {
    Incomplete {
        reasons: Vec<String>,
    },
    Refused {
        reasons: Vec<String>,
    },
    Complete {
        manifest_sha256: String,
        verdict_sha256: String,
    },
}

// Only the manifest validator in this module can supply this proof.
pub(super) struct Verified {
    expected: Expected,
    pub(super) manifest_sha256: String,
    pub(super) verdict_sha256: String,
}

impl Verified {
    // The date belongs to the checked attempt, so a retry after midnight
    // reconstructs exactly the same line. Earlier seals lacked this field.
    pub(super) fn date<'a>(&'a self, fallback: &'a str) -> &'a str {
        self.expected.checked_on.as_deref().unwrap_or(fallback)
    }

    pub(super) fn selected(c: &Context) -> Result<Self, String> {
        let path = directory(&c.repo, &c.path)?.join("expected.json");
        let bytes =
            fs::read(path).map_err(|e| format!("no expected attempt, repeat step check: {e}"))?;
        let expected: Expected = serde_json::from_slice(&bytes).map_err(|e| e.to_string())?;
        if expected.run.len() != 64
            || !expected.run.bytes().all(|b| b.is_ascii_hexdigit())
            || expected.candidate.as_ref() != Some(&c.revisions.step)
            || expected.step.as_ref() != Some(&c.declaration.step)
        {
            return Err("stale or invalid attempt selection".into());
        }
        if super::review_anchor::required() && matches!(expected.status, Status::Incomplete { .. })
        {
            return concrete::publication::partial(expected);
        }
        let Status::Complete {
            manifest_sha256,
            verdict_sha256,
        } = &expected.status
        else {
            return Err("required attempt did not complete".into());
        };
        Ok(Self {
            manifest_sha256: manifest_sha256.clone(),
            verdict_sha256: verdict_sha256.clone(),
            expected,
        })
    }

    pub(super) fn current(&self, c: &Context) -> Result<(), String> {
        self.expected
            .require_current(&directory(&c.repo, &c.path)?)
            .map_err(|e| e.to_string())
    }
}

pub(super) fn tracked(c: &Context) -> Result<bool, String> {
    directory(&c.repo, &c.path)?
        .try_exists()
        .map_err(|e| e.to_string())
}

pub(super) struct Attempt {
    dir: PathBuf,
    expected: Expected,
    _writer: File,
}

// Invalid spellings must still revoke an earlier run. Normalize without
// reading the declaration, which might have been deleted or replaced.
fn key(repo: &Path, declaration: &str) -> String {
    let path = repo.join(declaration.replace('\\', "/"));
    let mut relative = PathBuf::new();
    for part in path.strip_prefix(repo).unwrap_or(&path).components() {
        match part {
            Component::ParentDir => {
                relative.pop();
            }
            Component::Normal(name) => relative.push(name),
            _ => {}
        }
    }
    sha256_hex_bytes(relative.to_string_lossy().replace('\\', "/").as_bytes())
}

fn directory(repo: &Path, declaration: &str) -> Result<PathBuf, String> {
    Ok(super::revisions::common_dir(repo)?
        .join("lesscode/attempts")
        .join(key(repo, declaration)))
}

// An identity, not a credential. Separate process seeds distinguish
// simultaneous work in different checkouts and clocks with low resolution.
fn fresh_id() -> String {
    let now = std::time::SystemTime::now();
    let nonce = RandomState::new().hash_one((now, std::process::id()));
    sha256_hex_bytes(format!("{now:?}-{nonce}").as_bytes())
}

fn read_optional(path: &Path) -> io::Result<Option<Vec<u8>>> {
    match fs::read(path) {
        Ok(bytes) => Ok(Some(bytes)),
        Err(e) if e.kind() == ErrorKind::NotFound => Ok(None),
        Err(e) => Err(e),
    }
}

fn save(dir: &Path, name: &str, bytes: &[u8]) -> io::Result<()> {
    let tmp = dir.join("writing");
    let mut file = File::create(&tmp)?;
    file.write_all(bytes)?;
    file.sync_all()?;
    fs::rename(tmp, dir.join(name))?;
    #[cfg(unix)]
    if let Err(e) = File::open(dir).and_then(|d| d.sync_all()) {
        fs::remove_file(dir.join(name))?;
        return Err(e);
    }
    Ok(())
}

impl Attempt {
    pub(super) fn refusal(c: &Context, id: &str) -> Result<Value, String> {
        if id.len() != 64 || !id.bytes().all(|b| b.is_ascii_hexdigit()) {
            return Err("invalid refusal ID".into());
        }
        let path = directory(&c.repo, &c.path)?.join(format!("{id}.json"));
        let bytes = fs::read(path).map_err(|e| format!("missing refusal {id}: {e}"))?;
        let saved: Expected = serde_json::from_slice(&bytes).map_err(|e| e.to_string())?;
        if saved.run != id
            || saved.step.as_ref() != Some(&c.declaration.step)
            || !matches!(saved.status, Status::Refused { .. })
        {
            return Err("wrong refusal for this step".into());
        }
        Ok(saved.handoff.unwrap_or_default())
    }

    pub(super) fn run(&self) -> &str {
        &self.expected.run
    }

    pub(super) fn prior(&self) -> Option<&str> {
        self.expected.prior_refusal.as_deref()
    }

    pub(super) fn plan(&self) -> Option<&str> {
        self.expected.plan_sha256.as_deref()
    }

    /// Revoke the last selection even if opening the context or checking
    /// policy fails. A step with no review or history creates no state.
    pub(super) fn prepare(args: &CheckArgs) -> Result<(Context, Option<Self>), String> {
        let dir = directory(&args.repo, &args.declaration)?;
        let retry = dir
            .try_exists()
            .map_err(|e| e.to_string())?
            .then(|| Self::start(&dir))
            .transpose()
            .map_err(|e| e.to_string())?;
        let context = Context::open(&args.repo, &args.declaration)?;
        if Review::select(&context)?.is_none() {
            if retry.is_some() {
                return Err("a reviewed attempt cannot drop its required observer".into());
            }
            return Ok((context, None));
        }
        let mut attempt = match retry {
            Some(attempt) => attempt,
            None => Self::start(&dir).map_err(|e| e.to_string())?,
        };
        let plan = read_optional(&args.work.join("obligation.json")).map_err(|e| e.to_string())?;
        attempt
            .bind(
                &context.declaration.step,
                &context.revisions.step,
                plan.as_deref(),
            )
            .map_err(|e| e.to_string())?;
        Ok((context, Some(attempt)))
    }

    fn start(dir: &Path) -> io::Result<Self> {
        fs::create_dir_all(dir)?;
        let writer = File::options()
            .create(true)
            .truncate(false)
            .write(true)
            .open(dir.join("writer"))?;
        writer.try_lock()?;
        match fs::remove_file(dir.join("expected.json")) {
            Err(e) if e.kind() != ErrorKind::NotFound => return Err(e),
            _ => {}
        }
        #[cfg(unix)]
        File::open(dir)?.sync_all()?;
        let prior = read_optional(&dir.join("last-refusal"))?;
        let expected = Expected {
            run: fresh_id(),
            checked_on: Some(super::ledger::today()),
            step: None,
            candidate: None,
            plan_sha256: None,
            handoff: None,
            prior_refusal: prior
                .map(String::from_utf8)
                .transpose()
                .map_err(io::Error::other)?,
            status: Status::Incomplete { reasons: vec![] },
        };
        save(dir, "expected.json", &serde_json::to_vec(&expected)?)?;
        Ok(Self {
            dir: dir.to_owned(),
            expected,
            _writer: writer,
        })
    }

    fn bind(&mut self, step: &str, candidate: &str, plan: Option<&[u8]>) -> io::Result<()> {
        self.expected.step = Some(step.to_owned());
        self.expected.candidate = Some(candidate.to_owned());
        self.expected.plan_sha256 = plan.map(sha256_hex_bytes);
        save(
            &self.dir,
            "expected.json",
            &serde_json::to_vec(&self.expected)?,
        )
    }

    fn close(&self, status: Status, handoff: Option<Value>) -> io::Result<()> {
        self.expected.require_current(&self.dir)?;
        let mut final_state = self.expected.clone();
        final_state.status = status;
        final_state.handoff = handoff;
        let bytes = serde_json::to_vec(&final_state)?;
        if matches!(final_state.status, Status::Refused { .. }) {
            let id = &final_state.run;
            save(&self.dir, &format!("{id}.json"), &bytes)?;
            save(&self.dir, "last-refusal", id.as_bytes())?;
        }
        save(&self.dir, "expected.json", &bytes)
    }

    pub(super) fn finish(
        &self,
        result: &str,
        reasons: &[String],
        verified: Option<Verified>,
        handoff: Option<Value>,
    ) -> Result<(), String> {
        let reasons = reasons.to_vec();
        let status = match result {
            ACCEPTED => {
                let proof = verified.ok_or("no verified manifest")?;
                if proof.expected != self.expected
                    || self.expected.plan_sha256.is_none()
                    || proof.verdict_sha256.is_empty()
                {
                    return Err("unbound or stale manifest".into());
                }
                Status::Complete {
                    manifest_sha256: proof.manifest_sha256,
                    verdict_sha256: proof.verdict_sha256,
                }
            }
            REFUSED => Status::Refused { reasons },
            _ => Status::Incomplete { reasons },
        };
        self.close(status, handoff)
            .map_err(|e| format!("cannot close attempt: {e}"))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn proof(expected: &Expected) -> Verified {
        Verified {
            expected: expected.clone(),
            manifest_sha256: sha256_hex_bytes(b"fixture manifest"),
            verdict_sha256: sha256_hex_bytes(b"fixture verdict"),
        }
    }

    fn seal(attempt: Attempt) -> Expected {
        let mut sealed = attempt.expected.clone();
        let verified = proof(&sealed);
        sealed.status = Status::Complete {
            manifest_sha256: verified.manifest_sha256.clone(),
            verdict_sha256: verified.verdict_sha256.clone(),
        };
        attempt.finish(ACCEPTED, &[], Some(verified), None).unwrap();
        sealed
    }

    #[test]
    fn missing_selection_and_interrupted_retry_invalidate_a_sealed_result() {
        let dir = std::env::temp_dir().join(fresh_id());
        let start = || {
            let mut writer = Attempt::start(&dir).unwrap();
            writer
                .bind("step", "candidate", Some(b"same plan"))
                .unwrap();
            writer
        };
        let first = start();
        assert!(Attempt::start(&dir).is_err());
        assert!(first.finish(ACCEPTED, &[], None, None).is_err());
        let initial = first.expected.clone();
        let sealed = seal(first);
        sealed.require_current(&dir).unwrap();

        let retry = start();
        assert_ne!(retry.expected.run, initial.run);
        assert!(retry
            .finish(ACCEPTED, &[], Some(proof(&initial)), None)
            .is_err());
        let pending = retry.expected.clone();
        drop(retry); // interrupted before a verdict
        pending.require_current(&dir).unwrap();
        assert!(sealed.require_current(&dir).is_err());

        let reopened = start();
        fs::remove_file(dir.join("expected.json")).unwrap();
        assert!(reopened
            .finish(ACCEPTED, &[], Some(proof(&reopened.expected)), None)
            .is_err());
        drop(reopened);
        assert!(sealed.require_current(&dir).is_err());
        assert!(pending.require_current(&dir).is_err());

        let complete = seal(start());
        complete.require_current(&dir).unwrap();
        fs::create_dir(dir.join("writing")).unwrap();
        assert!(Attempt::start(&dir).is_err());
        assert!(complete.require_current(&dir).is_err());
        fs::remove_dir_all(dir).unwrap();
    }
}
