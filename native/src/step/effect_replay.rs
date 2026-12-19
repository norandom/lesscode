//! Replay verified project observations independently of threshold model enumeration.
//! These are observations within a reviewed path, never publication authority.
use crate::adapters::effects::{derive, Observation, Plan, Worker};
use serde::Serialize;

#[derive(Debug, Serialize)]
pub struct Comparison<'a> {
    pub original: Observation<'a>,
    pub candidate: Observation<'a>,
    pub issue: Option<&'static str>,
    pub first_difference: Option<usize>,
}

impl Comparison<'_> {
    pub fn agrees(&self) -> bool {
        self.issue.is_none()
            && self.first_difference.is_none()
            && self.original.gaps.is_empty()
            && self.candidate.gaps.is_empty()
    }
}

fn compatible(a: &Plan, b: &Plan) -> Result<(), &'static str> {
    if a.attempt == b.attempt {
        return Err("observation reused across arms");
    }
    if a.language != b.language
        || a.operation != b.operation
        || a.assumptions != b.assumptions
        || a.inputs.tools != b.inputs.tools
        || a.inputs.command != b.inputs.command
    {
        return Err("different observation contracts");
    }
    if a.call != b.call
        || a.inputs.artifacts.get(&a.call.path) != b.inputs.artifacts.get(&b.call.path)
    {
        return Err("different test bytes");
    }
    if a.definition.path != b.definition.path {
        return Err("selected provider changed");
    }
    Ok(())
}

pub fn compare<'a>(a: &'a Plan, left: &Worker, b: &'a Plan, right: &Worker) -> Comparison<'a> {
    let original = derive(a, left);
    let candidate = derive(b, right);
    let issue = compatible(a, b).err();
    let mut first_difference = None;
    if issue.is_none() {
        let x = &original.events;
        let y = &candidate.events;
        first_difference = x.iter().zip(y).position(|(l, r)| l.effect != r.effect);
        if first_difference.is_none()
            && x.len() != y.len()
            && original.gaps.is_empty()
            && candidate.gaps.is_empty()
        {
            first_difference = Some(x.len().min(y.len()));
        }
    }
    Comparison {
        original,
        candidate,
        issue,
        first_difference,
    }
}

/// Retain per-operation evidence even when a sibling could not be verified.
#[derive(Debug, Serialize)]
pub struct Review<'a> {
    pub comparisons: Vec<Comparison<'a>>,
    pub differences: Vec<usize>,
    pub incomplete: Vec<usize>,
}
impl Review<'_> {
    pub fn agrees(&self) -> bool {
        !self.comparisons.is_empty() && self.comparisons.iter().all(Comparison::agrees)
    }
}
pub fn review(comparisons: Vec<Comparison<'_>>) -> Review<'_> {
    let mut differences = vec![];
    let mut incomplete = vec![];
    for (i, pair) in comparisons.iter().enumerate() {
        if pair.issue.is_some() || !pair.original.gaps.is_empty() || !pair.candidate.gaps.is_empty()
        {
            incomplete.push(i);
        }
        if pair.first_difference.is_some() {
            differences.push(i);
        }
    }
    Review {
        comparisons,
        differences,
        incomplete,
    }
}
#[cfg(test)]
mod tests {
    use super::*;
    use crate::adapters::effects::{Effect, Gap};
    use serde::Deserialize;
    use std::collections::BTreeMap;

    #[derive(Deserialize)]
    struct Capture {
        plan: Plan,
        events: String,
    }
    impl Capture {
        fn worker(&self) -> Worker<'_> {
            Worker {
                attempt: &self.plan.attempt,
                inputs: &self.plan.inputs,
                events: &self.events,
                passed: true,
            }
        }
    }

    fn corpus() -> BTreeMap<String, BTreeMap<String, Capture>> {
        let text = include_str!("../../adapters/fixtures/direct-effects.json");
        let records: BTreeMap<String, BTreeMap<String, Capture>> =
            serde_json::from_str(text).unwrap();
        assert_eq!(records.len(), 5);
        records
    }

    #[test]
    fn unsupported_operations_are_located_even_with_equal_samples() {
        let cases = corpus();
        for (lang, operations) in crate::adapters::effects::unsupported_cases() {
            let arms = &cases[lang];
            let a = &arms["base"];
            let b = &arms["repeat"];
            for name in operations {
                let mut plan = b.plan.clone();
                plan.unsupported.push(Gap {
                    site: plan.call.clone(),
                    required: "read".into(),
                    reason: name.to_string(),
                });
                let c = compare(&a.plan, &a.worker(), &plan, &b.worker());
                assert!(!c.agrees() && c.first_difference.is_none());
                assert_eq!(c.candidate.gaps[0].reason, *name);
                assert_eq!(c.candidate.gaps[0].site, plan.call);
            }
        }
    }

    #[test]
    fn pre_error_effects() {
        for (lang, arms) in corpus() {
            let a = &arms["base"];
            let b = &arms["omit"];
            assert_eq!(a.plan.language, lang);
            for name in ["repeat", "equal"] {
                let next = &arms[name];
                let replay = compare(&a.plan, &a.worker(), &next.plan, &next.worker());
                assert!(replay.agrees(), "{lang} {replay:?}");
            }
            let replay = compare(&a.plan, &a.worker(), &b.plan, &b.worker());
            assert!(replay.issue.is_none() && !replay.agrees());
            let i = replay.first_difference.unwrap();
            let x = replay.original.events;
            let y = replay.candidate.events;
            assert_eq!(
                x[i].effect,
                Effect::Write {
                    before: 0,
                    after: 1
                }
            );
            assert_eq!(x[i + 1].effect, Effect::Error("denied".into()));
            assert_eq!(x[i + 1].effect, y[i].effect);
            assert_eq!(x[i + 2].effect, Effect::Read(1));
            assert_eq!(y[i + 1].effect, Effect::Read(0));
            assert!(replay.original.gaps.is_empty() && replay.candidate.gaps.is_empty());
        }
    }

    #[test]
    fn stale_or_unordered() {
        for arms in corpus().values() {
            let a = &arms["base"];
            let b = &arms["repeat"];
            let refuse = |w: Worker| assert!(!compare(&a.plan, &a.worker(), &b.plan, &w).agrees());
            refuse(a.worker());
            for (old, new) in [
                ("guard 1", "guard 0"),
                ("write 0", "write 3"),
                ("read 1", "read 0"),
            ] {
                refuse(Worker {
                    events: &b.events.replace(old, new),
                    ..b.worker()
                });
            }
            refuse(Worker {
                passed: false,
                ..b.worker()
            });
            for file in b.plan.inputs.artifacts.keys() {
                let mut different = b.plan.inputs.clone();
                different.artifacts.insert(file.clone(), "a".repeat(64));
                refuse(Worker {
                    inputs: &different,
                    ..b.worker()
                });
            }
            let mut rows: Vec<_> = b.events.lines().collect();
            for i in 0..rows.len() {
                let mut dropped = rows.clone();
                dropped.remove(i);
                refuse(Worker {
                    events: &dropped.join("\n"),
                    ..b.worker()
                });
                if i > 0 {
                    rows.swap(i - 1, i);
                    refuse(Worker {
                        events: &rows.join("\n"),
                        ..b.worker()
                    });
                    rows.swap(i - 1, i);
                }
            }
        }
    }

    #[test]
    fn observed_dispatch_is_not_exhaustive() {
        for arms in corpus().values() {
            let a = &arms["base"];
            let other = &arms["alternate"];
            let b = &arms["repeat"];
            let c = &arms["omit"];
            let alternative = derive(&other.plan, &other.worker());
            assert!(alternative.gaps.is_empty());
            assert!(alternative
                .events
                .iter()
                .any(|e| e.effect == Effect::Read(0)));
            assert_ne!(other.plan.definition.path, a.plan.definition.path);
            let mut unresolved = a.plan.clone();
            unresolved.resolved = None;
            let result = compare(&unresolved, &a.worker(), &b.plan, &b.worker());
            assert!(!result.agrees() && result.first_difference.is_none());
            assert_eq!(result.original.gaps[0].required, "load");
            assert_eq!(result.original.plan.alternatives.len(), 2);
            assert!(result
                .original
                .plan
                .alternatives
                .contains(&other.plan.definition));
            let changed = compare(&unresolved, &a.worker(), &c.plan, &c.worker());
            assert!(changed.first_difference.is_some() && !changed.original.gaps.is_empty());
        }
    }

    #[test]
    fn one_sample_cannot_resolve_conditional_dispatch() {
        let text = include_str!("../../adapters/fixtures/conditional-effects.json");
        let records: BTreeMap<String, BTreeMap<String, Capture>> =
            serde_json::from_str(text).unwrap();
        assert_eq!(records.len(), 5);
        for (lang, arms) in records {
            let a = &arms["sample"];
            let b = &arms["again"];
            let c = &arms["other"];
            let repeated = compare(&a.plan, &a.worker(), &b.plan, &b.worker());
            assert!(
                !repeated.agrees()
                    && repeated.issue.is_none()
                    && repeated.first_difference.is_none()
            );
            for result in [&repeated.original, &repeated.candidate] {
                assert_eq!(result.gaps.len(), 1, "{lang} {result:?}");
                assert_eq!(result.gaps[0].required, "load");
                assert_eq!(result.gaps[0].site, result.plan.call);
                let affected = &result.affected;
                assert!(affected["load"].iter().any(|k| k == "read"));
                assert!(!affected["load"].iter().any(|k| k == "before"));
                assert!(result.events.iter().any(|e| e.effect == Effect::Read(1)));
                assert!(result.plan.alternatives.contains(&a.plan.definition));
                assert!(result.plan.alternatives.contains(&c.plan.definition));
            }
            assert_eq!(a.plan.call, c.plan.call);
            assert_ne!(a.plan.inputs.snapshot, c.plan.inputs.snapshot);
            fn sources(p: &Plan) -> BTreeMap<&str, &str> {
                p.inputs
                    .artifacts
                    .iter()
                    .filter(|(k, _)| k.starts_with("src/"))
                    .map(|(k, v)| (k.as_str(), v.as_str()))
                    .collect()
            }
            assert_eq!(sources(&a.plan), sources(&c.plan));
            assert_ne!(a.plan.definition, c.plan.definition);
            let other = derive(&c.plan, &c.worker());
            assert!(other.events.iter().any(|e| e.effect == Effect::Read(0)));
            assert_eq!(other.gaps.len(), 1);
        }
    }

    #[test]
    fn unrelated_checks_keep_their_own_decisions() {
        assert!(!review(vec![]).agrees());
        let cases = corpus();
        let mut pairs = Vec::new();
        for group in cases.values() {
            let a = &group["base"];
            let b = &group["repeat"];
            let c = &group["omit"];
            let d = &group["equal"];
            pairs.push(compare(&a.plan, &a.worker(), &b.plan, &b.worker()));
            pairs.push(compare(&a.plan, &a.worker(), &c.plan, &c.worker()));
            pairs.push(compare(
                &a.plan,
                &a.worker(),
                &d.plan,
                &Worker {
                    events: "",
                    ..d.worker()
                },
            ));
        }
        let result = review(pairs);
        assert!(!result.agrees());
        assert_eq!(result.differences, [1, 4, 7, 10, 13]);
        assert_eq!(result.incomplete, [2, 5, 8, 11, 14]);
        assert!(result.comparisons.iter().step_by(3).all(Comparison::agrees));
    }
}
