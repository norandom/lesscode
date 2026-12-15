//! One finite query over calibrated trial records. A bounded result
//! belongs to this comparison only. The step owns the ordinary checks.
use super::{domain::TOTAL, Calibration, Divergence, Record, Replay, Validation};
use crate::adapters::driver::solver::{bindings, Solver, Term};
use serde::Serialize;
use std::collections::BTreeMap;
use std::fmt::Write;
use std::fs;
use std::path::Path;

#[derive(Debug, Serialize)]
pub struct Solution<'a> {
    #[serde(skip)]
    pub(in crate::step) generated: BTreeMap<String, String>,
    pub solver: Solver,
    pub inputs: usize,
    pub outcome: Outcome<'a>,
}

#[derive(Debug, Serialize)]
#[serde(tag = "status", rename_all = "snake_case")]
pub enum Outcome<'a> {
    BoundedUnsat,
    Sat {
        first: Box<Witness<'a>>,
        witness: Box<Witness<'a>>,
    },
}

#[derive(Debug, Serialize)]
pub struct Witness<'a> {
    pub difference: Divergence<'a>,
    pub locations: [String; 2],
    pub consumed: [Option<[u32; 2]>; 2],
    pub replay: [Record; 2],
}

// The key includes the ordered streams, presentation, signed zero and
// diagnostic bytes. Check the concrete representative of every class,
// including when an ID is reused on another input or the opposite side.
#[derive(Default)]
struct Partition<'a>(BTreeMap<Vec<u8>, (usize, &'a Record)>);

impl<'a> Partition<'a> {
    fn id(&mut self, predicted: &Record, actual: &'a Record) -> Result<usize, String> {
        let key = serde_json::to_vec(predicted).map_err(|e| e.to_string())?;
        let next = self.0.len();
        let (id, representative) = self.0.entry(key).or_insert((next, actual));
        if predicted != actual || *representative != actual {
            return Err("record partition disagrees with execution".into());
        }
        Ok(*id)
    }
}

fn query(checked: &Calibration<'_>) -> Result<String, String> {
    if !checked.complete() {
        return Err("incomplete model coverage".into());
    }
    let run = checked.enumeration();
    let mut ids = Partition::default();
    let mut text = String::from("(set-logic QF_LIA)\n(declare-const history Int)\n(assert (or\n");
    let mut differences = Vec::new();
    for i in 0..TOTAL {
        let a = ids.id(
            &checked.original().predictions()[i],
            &run.original().records()[i],
        )?;
        let b = ids.id(
            &checked.candidate().predictions()[i],
            &run.candidate().records()[i],
        )?;
        if a != b {
            differences.push(i);
        }
        writeln!(text, " (and (= history {i}) (distinct {a} {b}))").unwrap();
    }
    if differences != checked.differences() {
        return Err("encoded differences disagree with execution".into());
    }
    Ok(text + "))\n(check-sat)\n")
}

fn assignment(reply: &[Term], differences: &[usize]) -> Result<usize, String> {
    let [Term::Word(status), values] = reply else {
        return Err(format!("invalid witness response: {reply:?}"));
    };
    if status != "sat" {
        return Err(format!("inconsistent witness response: {status}"));
    }
    let values = bindings(values, &["history".into()])?;
    let word = &values["history"];
    let index = word.parse::<usize>().map_err(|_| "invalid history")?;
    if *word != index.to_string() || index >= TOTAL || !differences.contains(&index) {
        return Err(format!("history {word} is not a validated difference"));
    }
    Ok(index)
}

fn check_answer(sat: bool, differences: &[usize]) -> Result<(), String> {
    if sat == differences.is_empty() {
        return Err("solver answer contradicts concrete differences".into());
    }
    Ok(())
}

fn site(side: &Validation, record: &Record, stop: bool) -> Result<String, String> {
    side.coverage()
        .ok_or("missing coverage")?
        .decision_site(record, stop)
}

fn fresh(arm: &Replay, case: &Divergence<'_>) -> Result<Record, String> {
    // The sealed image starts a new process with a fresh address space.
    let arm = arm.arm();
    arm.executable
        .observe(case.index, case.case.input(), arm.deadline)
        .map_err(|e| e.to_string())
}

fn confirm(expected: [&Record; 2], replay: &[Record; 2]) -> Result<(), String> {
    if expected != replay.each_ref() || replay[0] == replay[1] {
        return Err("inconsistent witness replay".into());
    }
    Ok(())
}

impl<'a> Calibration<'a> {
    pub(in crate::step) fn confirm_difference(
        &self,
        difference: &Divergence<'_>,
    ) -> Result<[Record; 2], String> {
        let run = self.enumeration();
        let replay = [
            fresh(run.original(), difference)?,
            fresh(run.candidate(), difference)?,
        ];
        confirm([difference.original, difference.candidate], &replay)?;
        Ok(replay)
    }

    fn replay(&self, index: usize) -> Result<Box<Witness<'a>>, String> {
        let difference = self.divergence(index).ok_or("no observable difference")?;
        let run = self.enumeration();
        let replay = self.confirm_difference(&difference)?;
        let stop = difference.observation == "stop";
        let locations = [
            site(self.original(), difference.original, stop)?,
            site(self.candidate(), difference.candidate, stop)?,
        ];
        Ok(Box::new(Witness {
            difference,
            locations,
            consumed: [
                run.original().consumed()[index],
                run.candidate().consumed()[index],
            ],
            replay,
        }))
    }

    fn verify(&self) -> Result<(), String> {
        let run = self.enumeration();
        for arm in [run.original(), run.repeat(), run.candidate()] {
            arm.arm().verify().map_err(|e| e.to_string())?;
        }
        Ok(())
    }

    fn ask(&self, solver: &Solver, text: &str) -> Result<Outcome<'a>, String> {
        let sat = solver.satisfiable("difference", text)?;
        check_answer(sat, self.differences())?;
        if !sat {
            return Ok(Outcome::BoundedUnsat);
        }
        let reply = solver.ask("assignment", &format!("{text}(get-value (history))\n"))?;
        let index = assignment(&reply, self.differences())?;
        Ok(Outcome::Sat {
            first: self.replay(self.differences()[0])?,
            witness: self.replay(index)?,
        })
    }

    /// Require a new directory so a failed run cannot inherit an old answer.
    /// The caller still owns this calibration and all independent differences
    /// on failure. Only a completed exchange gets a solution receipt.
    pub fn solve(&self, path: &Path, out: &Path) -> Result<Solution<'a>, String> {
        let text = query(self)?;
        self.verify()?;
        fs::create_dir(out).map_err(|e| format!("{}: {e}", out.display()))?;
        let save =
            |name: &str, data: Vec<u8>| fs::write(out.join(name), data).map_err(|e| e.to_string());
        let calibration = serde_json::to_vec(self).map_err(|e| e.to_string())?;
        let mut generated = BTreeMap::from([
            (
                "exchange/calibration.json".into(),
                super::sha256_hex(&calibration),
            ),
            (
                "exchange/difference.smt2".into(),
                super::sha256_hex(text.as_bytes()),
            ),
        ]);
        save("calibration.json", calibration)?;
        let solver = Solver::preflight(path, out)?;
        let outcome = self.ask(&solver, &text)?;
        self.verify()?;
        generated.extend(solver.receipts());
        let mut result = Solution {
            generated,
            solver,
            inputs: TOTAL,
            outcome,
        };
        let bytes = serde_json::to_vec(&result).map_err(|e| e.to_string())?;
        result
            .generated
            .insert("exchange/solution.json".into(), super::sha256_hex(&bytes));
        save("solution.json", bytes)?;
        Ok(result)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::adapters::driver::solver::terms;

    fn observation(stderr: &[u8]) -> Record {
        let wire = br#"["v","v",0,[],{"task_set":"","check":"","model":"","host":"",
            "quick":false,"repairs":2,"trials":0,"not_run":0,"first_passed":0,"passed":0,
            "calls":0,"output_tokens":0,"seconds":0.0,"verdict":"v","why":null}]"#;
        Record::decode(wire, stderr).unwrap()
    }

    #[test]
    fn ids_preserve_diagnostics_and_refuse_false_classes() {
        let a = observation(&[]);
        let b = observation(&[255]);
        let c = observation(&[]);
        let mut ids = Partition::default();
        assert_eq!(ids.id(&a, &a), Ok(0));
        assert_eq!(ids.id(&b, &b), Ok(1));
        assert_eq!(ids.id(&a, &c), Ok(0));
        assert!(ids.id(&b, &c).is_err());
        ids.0.insert(serde_json::to_vec(&a).unwrap(), (1, &b));
        assert!(ids.id(&a, &a).is_err());
    }

    #[test]
    fn only_a_single_canonical_in_range_divergent_assignment_is_valid() {
        let read = |s| assignment(&terms(s).unwrap(), &[0, 4108]);
        assert_eq!(read("sat\n((history 4108))"), Ok(4108));
        assert_eq!(read("sat ((history 0))"), Ok(0));
        for s in [
            "sat",
            "unknown",
            "unknown ((history 0))",
            "unsat ((history 0))",
            "sat ((history 0)) sat",
            "sat ((history 1))",
            "sat ((other 0))",
            "sat ((history 0) (history 0))",
            "sat ((history (- 1)))",
            "sat ((history +0))",
            "sat ((history 00))",
            "sat ((history 1.2))",
            "sat ((history 18446744073709551616))",
        ] {
            assert!(read(s).is_err(), "{s}");
        }
        let outside = terms("sat ((history 4109))").unwrap();
        assert!(assignment(&outside, &[4109]).is_err());
    }

    #[test]
    fn solver_cannot_overrule_either_concrete_outcome() {
        assert!(check_answer(false, &[5]).is_err());
        assert!(check_answer(true, &[]).is_err());
        assert!(check_answer(true, &[5]).is_ok());
        assert!(check_answer(false, &[]).is_ok());
    }

    #[test]
    fn replay_must_reproduce_both_records_and_the_difference() {
        let (a, b) = (observation(&[]), observation(&[1]));
        let replay = [observation(&[]), observation(&[1])];
        confirm([&a, &b], &replay).unwrap();
        assert!(confirm([&b, &a], &replay).is_err());
        assert!(confirm([&a, &b], &[observation(&[]), observation(&[2])]).is_err());
        assert!(confirm([&a, &a], &[observation(&[]), observation(&[])]).is_err());
    }
}
