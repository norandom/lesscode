//! Concrete executions only. Model coverage and comparisons are independent.
use super::{domain::TOTAL, observer::compatible, reviewed_cases, Arm, Case, Failure, Record};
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
    pub(in crate::step) fn controls(
        &self,
        repo: &Path,
        out: &Path,
        generated: &mut std::collections::BTreeMap<String, String>,
    ) -> Result<(), String> {
        for (name, equivalent) in [("equivalent", true), ("planted", false)] {
            let replay = self
                .challenge(repo, equivalent)
                .map_err(|e| e.to_string())?;
            let validation = super::calibration::validate(&replay, &self.cases);
            let differences = self
                .original
                .records
                .iter()
                .zip(&replay.records)
                .filter(|(a, b)| a != b)
                .count();
            let accepted = validation.refusal().is_none() && (differences == 0) == equivalent;
            let data = serde_json::to_vec(&(accepted, differences, &replay, &validation))
                .map_err(|e| e.to_string())?;
            let file = format!("{name}.json");
            generated.insert(file.clone(), super::sha256_hex(&data));
            std::fs::write(out.join(file), data).map_err(|e| e.to_string())?;
            if !accepted {
                return Err(format!(
                    "{name} control failed: {differences} differences, {:?}",
                    validation.refusal()
                ));
            }
        }
        Ok(())
    }

    fn challenge(&self, repo: &Path, equivalent: bool) -> Result<Replay, Failure> {
        let original = self.original.arm.identity();
        let arm = Arm::build_variant(repo, &original.revision, Some(equivalent))?;
        compatible(original, arm.identity(), false)?;
        if arm.identity().inputs == original.inputs {
            return Err(Failure::Input("unchanged control".into()));
        }
        let inputs = Inputs {
            cases: self.cases.clone(),
            words: self
                .cases
                .iter()
                .map(|case| case.input().to_vec())
                .collect(),
        };
        inputs.capture(arm)
    }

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
