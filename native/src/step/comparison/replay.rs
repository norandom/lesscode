//! Concrete executions only. Model coverage and comparisons are independent.
use super::{domain::TOTAL, reviewed_cases, Arm, BuildIdentity, Case, Failure, Record};
use serde::{Serialize, Serializer};
use std::path::Path;

#[derive(Debug, Serialize)]
pub struct Enumeration {
    method: &'static str,
    mutation_credit: bool,
    search_credit: bool,
    cases: Vec<Case>,
    original: Replay,
    repeat: Replay,
    candidate: Replay,
}

impl Enumeration {
    pub fn cases(&self) -> &[Case] {
        &self.cases
    }
    pub fn original(&self) -> &Replay {
        &self.original
    }
    pub fn repeat(&self) -> &Replay {
        &self.repeat
    }
    pub fn candidate(&self) -> &Replay {
        &self.candidate
    }
}

#[derive(Debug, Serialize)]
pub struct Replay {
    #[serde(rename = "identity", serialize_with = "identity")]
    arm: Arm,
    records: Vec<Record>,
    consumed: Vec<Option<[u32; 2]>>,
}

fn identity<S: Serializer>(arm: &Arm, serializer: S) -> Result<S::Ok, S::Error> {
    arm.identity().serialize(serializer)
}

impl Replay {
    pub fn arm(&self) -> &Arm {
        &self.arm
    }
    pub fn records(&self) -> &[Record] {
        &self.records
    }
    /// Indexed like records. None for direct counts, [calls, failure mask]
    /// for the prefix actually requested, including the empty script.
    pub fn consumed(&self) -> &[Option<[u32; 2]>] {
        &self.consumed
    }
}

struct Inputs {
    cases: Vec<Case>,
    words: Vec<Vec<u32>>,
}

impl Inputs {
    fn capture(&self, arm: Arm) -> Result<Replay, Failure> {
        let records = arm.capture(&self.words)?;
        if records.len() != TOTAL {
            return Err(Failure::Input("incomplete trial records".into()));
        }
        let consumed = self
            .cases
            .iter()
            .zip(&records)
            .map(|(case, record)| case.consumed(record.stop()))
            .collect::<Result<_, _>>()?;
        Ok(Replay {
            arm,
            records,
            consumed,
        })
    }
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
fn compatible(base: &BuildIdentity, arm: &BuildIdentity, repeat: bool) -> Result<(), Failure> {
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

fn stable(original: &[Record], repeat: &[Record]) -> Result<(), Failure> {
    if original.len() != TOTAL || repeat.len() != TOTAL {
        return Err(Failure::Input("incomplete repeated trial records".into()));
    }
    if let Some(index) = original.iter().zip(repeat).position(|(a, b)| a != b) {
        return Err(Failure::Unstable { index });
    }
    Ok(())
}

/// Use one immutable sequence and one independent build deadline per run.
/// Resolve the repeated original by its committed ID, even for a moving ref.
pub fn enumerate(repo: &Path, base: &str, candidate: &str) -> Result<Enumeration, Failure> {
    let cases = reviewed_cases()?;
    let words = cases.iter().map(|case| case.input().to_vec()).collect();
    let inputs = Inputs { cases, words };
    let original = inputs.capture(Arm::build(repo, base)?)?;
    let identity = original.arm.identity();
    let repeat = Arm::build(repo, &identity.revision)?;
    compatible(identity, repeat.identity(), true)?;
    let repeat = inputs.capture(repeat)?;
    stable(&original.records, &repeat.records)?;
    let candidate = Arm::build(repo, candidate)?;
    compatible(identity, candidate.identity(), false)?;
    let candidate = inputs.capture(candidate)?;
    Ok(Enumeration {
        method: "enumeration",
        mutation_credit: false,
        search_credit: false,
        cases: inputs.cases,
        original,
        repeat,
        candidate,
    })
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

    #[test]
    fn stability_checks_every_record_including_diagnostics() {
        let report = br#"["v","v",0,[],{"task_set":"","check":"","model":"","host":"",
            "quick":false,"repairs":2,"trials":0,"not_run":0,"first_passed":0,"passed":0,
            "calls":0,"output_tokens":0,"seconds":0.0,"verdict":"v","why":null}]"#;
        let run = || {
            (0..TOTAL)
                .map(|_| Record::decode(report, &[]).unwrap())
                .collect::<Vec<_>>()
        };
        let mut first = run();
        let mut repeat = run();
        assert!(stable(&first, &repeat[1..]).is_err());
        let index = TOTAL - 1;
        repeat[index].stderr.push(255);
        assert!(
            matches!(stable(&first, &repeat), Err(Failure::Unstable { index: i }) if i == index)
        );
        first[index].stderr.push(255);
        stable(&first, &repeat).unwrap();
        repeat.swap(0, index);
        assert!(matches!(
            stable(&first, &repeat),
            Err(Failure::Unstable { index: 0 })
        ));
    }
}
