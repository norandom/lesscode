//! Build and capture the reviewed observer, and check that each arm
//! changed only the inputs permitted by the trial contract.
mod build;
mod capture;
use super::effects::Record;
use crate::receipt::sha256_hex;
pub(crate) use build::compile;
pub(crate) use capture::Image;
use serde::Serialize;
use std::collections::BTreeMap;
use std::time::{Duration, Instant};

/// Two isolated challenges to the original. Rename the helper used in
/// the loop, or plant a wrong stop decision. Never edit the repository.
pub(crate) fn challenge(root: &std::path::Path, equivalent: bool) -> Result<(), Failure> {
    use syn::visit::Visit;
    let path = root.join("src/measure.rs");
    let mut source = std::fs::read_to_string(&path)?;
    let model = super::derive(&source).map_err(|e| Failure::Input(e.reason.into()))?;
    if equivalent {
        let super::expr::Op::Call(helper) = &model.stop.op else {
            return Err(Failure::Input("no stop helper to rename".into()));
        };
        let mut rename = Rename {
            helper,
            positions: vec![],
        };
        rename.visit_file(&syn::parse_file(&source).map_err(|e| Failure::Input(e.to_string()))?);
        for offset in rename.positions.into_iter().rev() {
            source.insert_str(offset, "control_");
        }
    } else {
        source.replace_range(model.ranges()[1].clone(), "failed == 0");
    }
    std::fs::write(path, source)?;
    Ok(())
}

struct Rename<'a> {
    helper: &'a str,
    positions: Vec<usize>,
}

impl<'ast> syn::visit::Visit<'ast> for Rename<'_> {
    fn visit_ident(&mut self, ident: &'ast syn::Ident) {
        if ident == self.helper {
            self.positions.push(ident.span().byte_range().start);
        }
    }
}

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

pub(crate) fn remaining(deadline: Instant) -> Result<Duration, Failure> {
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

fn same_settings(base: &BuildIdentity, arm: &BuildIdentity) -> bool {
    base.rustc == arm.rustc
        && base.cargo == arm.cargo
        && base.flags == arm.flags
        && base.observer == arm.observer
        && base.dependencies == arm.dependencies
}

// Both images are independently verified by Arm::capture. Disposable build
// paths may change their bytes. Only the candidate may edit the decision file.
pub(crate) fn compatible(
    base: &BuildIdentity,
    arm: &BuildIdentity,
    repeat: bool,
) -> Result<(), Failure> {
    if !same_settings(base, arm) {
        return Err(Failure::Input("mismatched trial build settings".into()));
    }
    if repeat && base.revision != arm.revision {
        return Err(Failure::Input("original revision changed".into()));
    }
    if base.inputs.keys().ne(arm.inputs.keys())
        || base.inputs.iter().any(|(path, digest)| {
            (repeat || *path != "src/measure.rs") && arm.inputs.get(path) != Some(digest)
        })
    {
        return Err(Failure::Input("mismatched trial build inputs".into()));
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    fn build() -> BuildIdentity {
        BuildIdentity {
            revision: "base".into(),
            inputs: [
                ("src/measure.rs", "original".into()),
                ("Cargo.lock", "lock".into()),
            ]
            .into(),
            observer: "trial-counts-v1",
            rustc: "rustc".into(),
            cargo: "cargo".into(),
            flags: &["--offline", "--locked"],
            dependencies: [("serde".into(), "digest".into())].into(),
            executable_sha256: "image".into(),
        }
    }

    #[test]
    fn only_the_candidate_can_change_the_decision() {
        let base = build();
        let mut other = build();
        other.executable_sha256 = "rebuilt".into();
        compatible(&base, &other, true).unwrap();
        other.inputs.insert("src/measure.rs", "step".into());
        assert!(compatible(&base, &other, true).is_err());
        other.revision = "candidate".into();
        compatible(&base, &other, false).unwrap();
        other.inputs.remove("src/measure.rs");
        assert!(compatible(&base, &other, false).is_err());
    }

    #[test]
    fn both_builds_require_matching_settings_and_fixed_inputs() {
        let edits: [fn(&mut BuildIdentity); 7] = [
            |a| a.rustc.clear(),
            |a| a.cargo.clear(),
            |a| a.observer = "other",
            |a| a.flags = &["--locked"],
            |a| a.dependencies.clear(),
            |a| a.inputs.get_mut("Cargo.lock").unwrap().clear(),
            |a| a.inputs.clear(),
        ];
        for edit in edits {
            let mut arm = build();
            edit(&mut arm);
            for repeat in [true, false] {
                assert!(compatible(&build(), &arm, repeat).is_err());
            }
        }
    }
}
