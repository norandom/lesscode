//! Derive a single reviewed error path from a trusted project observer.
//! Source, build and worker evidence come from the runner. No ledger decisions.
//! Each window covers one logical object, named by its input. The reviewed test
//! reads that same object through an alias after catching a denial. Other paths,
//! including a successful return or a second write, require another contract.
use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;

#[derive(Clone, Debug, Deserialize, Serialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct Site {
    pub path: String,
    pub line: usize,
    pub column: usize,
}

/// The review and the execution each identify their own inputs and build outputs.
#[derive(Clone, Debug, Deserialize, Serialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct Inputs {
    pub snapshot: String,
    pub artifacts: BTreeMap<String, String>,
    pub tools: BTreeMap<String, String>,
    pub command: Vec<String>,
}

#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Plan {
    pub language: String,
    pub operation: String,
    pub assumptions: Vec<String>,
    pub attempt: String,
    pub inputs: Inputs,
    pub entry: String,
    pub loaded: String,
    pub call: Site,
    pub definition: Site,
    /// Absent when a single observed load cannot settle dispatch.
    pub resolved: Option<Site>,
    pub alternatives: Vec<Site>,
    pub writes: bool,
    pub locations: BTreeMap<String, Site>,
    /// Unavailable language operations identified during review of this path.
    /// Empty only for a closed observation with every operation supported.
    pub unsupported: Vec<Gap>,
}

#[derive(Clone, Debug)]
pub struct Worker<'a> {
    pub attempt: &'a str,
    pub inputs: &'a Inputs,
    pub events: &'a str,
    pub passed: bool,
}

#[derive(Clone, Debug, PartialEq, Eq, Serialize)]
pub enum Effect {
    Input(String),
    Before(u64),
    Properties {
        missing_present: bool,
        undefined_present: bool,
        value_type: String,
        null_value: String,
    },
    Call,
    Guard(bool),
    Write {
        before: u64,
        after: u64,
    },
    Error(String),
    Read(u64),
    Exit,
}

#[derive(Debug, Serialize)]
pub struct Event {
    pub ordinal: usize,
    pub site: Site,
    pub effect: Effect,
}

#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Gap {
    pub site: Site,
    pub required: String,
    pub reason: String,
}

#[derive(Debug, Serialize)]
pub struct Observation<'a> {
    pub plan: &'a Plan,
    pub events: Vec<Event>,
    pub gaps: Vec<Gap>,
    pub affected: BTreeMap<String, Vec<String>>,
}

fn digest(s: &str) -> bool {
    s.len() == 64 && s.bytes().all(|b| b.is_ascii_hexdigit())
}

impl Inputs {
    fn covers(&self, site: &Site) -> bool {
        site.line > 0 && !site.path.is_empty() && self.artifacts.contains_key(&site.path)
    }
    fn valid(&self) -> bool {
        digest(&self.snapshot)
            && !self.tools.is_empty()
            && !self.artifacts.is_empty()
            && self.command.first().is_some_and(|s| !s.is_empty())
            && self
                .tools
                .iter()
                .chain(&self.artifacts)
                .all(|(p, h)| !p.is_empty() && digest(h))
    }
}

impl Plan {
    fn validate(&self, w: &Worker) -> Result<(), &'static str> {
        if self.attempt.is_empty() || self.attempt != w.attempt || !w.passed {
            return Err("unavailable or different test invocation");
        }
        if !self.inputs.valid() || &self.inputs != w.inputs {
            return Err("changed source, test, tools, build inputs or artifacts");
        }
        if self.operation.is_empty()
            || self.call.path == self.definition.path
            || self.assumptions.is_empty()
            || self.assumptions.iter().any(String::is_empty)
            || !self.inputs.covers(&self.call)
            || !self.inputs.covers(&self.definition)
            || !self.alternatives.contains(&self.definition)
            || self.alternatives.iter().any(|d| !self.inputs.covers(d))
        {
            return Err("unreviewed call or provider");
        }
        if self
            .resolved
            .as_ref()
            .is_some_and(|s| s != &self.definition)
        {
            return Err("loaded a different definition");
        }
        if self.entry.is_empty()
            || self.loaded.is_empty()
            || w.events.lines().next() != Some(&format!("entry {}", self.entry))
        {
            return Err("missing or different worker test entry");
        }
        Ok(())
    }

    fn required(&self) -> Result<Vec<&'static str>, &'static str> {
        let mut keys = vec!["input", "before"];
        match self.language.as_str() {
            "javascript" | "typescript" => keys.push("tags"),
            "python" | "java" | "rust" => (),
            _ => return Err("unsupported adapter"),
        }
        keys.extend(["load", "guard"]);
        if self.writes {
            keys.push("write");
        }
        keys.extend(["error", "read", "exit"]);
        Ok(keys)
    }

    fn location(&self, key: &str) -> Option<&Site> {
        let expected = match key {
            "load" | "guard" | "write" => &self.definition.path,
            _ => &self.call.path,
        };
        self.locations
            .get(key)
            .filter(|site| site.path == *expected && self.inputs.covers(site))
    }
}

fn decode(plan: &Plan, key: &str, text: &str) -> Option<Effect> {
    use Effect::*;
    match key {
        "input" if !text.is_empty() => Some(Input(text.into())),
        "before" => Some(Before(text.parse().ok()?)),
        "tags" => {
            let mut fields = text.split(' ');
            let missing_present = fields.next()?.parse().ok()?;
            let undefined_present = fields.next()?.parse().ok()?;
            let value_type = fields.next()?.to_owned();
            let null_value = fields.next()?.to_owned();
            (fields.next().is_none() && !value_type.is_empty() && !null_value.is_empty()).then_some(
                Properties {
                    missing_present,
                    undefined_present,
                    value_type,
                    null_value,
                },
            )
        }
        "load" if text == plan.loaded => Some(Call),
        "guard" if text == "1" => Some(Guard(true)),
        "write" => {
            let (before, after) = text.split_once(' ')?;
            Some(Write {
                before: before.parse().ok()?,
                after: after.parse().ok()?,
            })
        }
        "error" if !text.is_empty() => Some(Error(text.into())),
        "read" => Some(Read(text.parse().ok()?)),
        "exit" if text == "normal" => Some(Exit),
        _ => None,
    }
}

impl Observation<'_> {
    fn check_state(&mut self) {
        let mut current = None;
        for event in &self.events {
            match event.effect {
                Effect::Before(value) => current = Some(value),
                Effect::Write { before, after } if current == Some(before) => current = Some(after),
                Effect::Write { .. } => {
                    self.gap("write", "prior value disagrees with observed state");
                    return;
                }
                Effect::Read(value) if current != Some(value) => {
                    self.gap("read", "alias read lacks a matching state transition");
                    return;
                }
                _ => (),
            }
        }
    }

    fn gap(&mut self, required: &str, reason: &str) {
        let site = if required == "load" && self.plan.resolved.is_none() {
            &self.plan.call
        } else {
            self.plan.locations.get(required).unwrap_or(&self.plan.call)
        };
        self.gaps.push(Gap {
            site: site.clone(),
            required: required.into(),
            reason: reason.into(),
        })
    }

    fn collect(&mut self, w: &Worker) -> Result<(), &'static str> {
        self.plan.validate(w)?;
        let mut rows = w.events.lines().skip(1);
        for (i, key) in self.plan.required()?.into_iter().enumerate() {
            let Some(site) = self.plan.location(key) else {
                self.gap(key, "missing source location");
                break;
            };
            let effect = rows
                .next()
                .and_then(|line| line.split_once(' '))
                .filter(|(k, _)| *k == key)
                .and_then(|(_, v)| decode(self.plan, key, v));
            let Some(effect) = effect else {
                self.gap(key, "missing, unexpected or out-of-order effect");
                break;
            };
            self.events.push(Event {
                ordinal: i,
                site: site.clone(),
                effect,
            });
        }
        self.check_state();
        if self.plan.resolved.is_none() {
            self.gap("load", "unresolved provider despite observed call");
        }
        if rows.next().is_some() && self.gaps.is_empty() {
            self.gap("exit", "unconsumed events");
        }
        Ok(())
    }
}

pub fn derive<'a>(plan: &'a Plan, w: &Worker) -> Observation<'a> {
    let mut result = Observation {
        plan,
        events: vec![],
        gaps: plan.unsupported.clone(),
        affected: BTreeMap::new(),
    };
    if let Err(e) = result.collect(w) {
        result.gap("entry", e);
    }
    result.affected = result.dependencies();
    result
}

impl Observation<'_> {
    /// A missing prerequisite taints the rest of this operation only.
    /// Input and earlier events stay available for diagnosis.
    fn dependencies(&self) -> BTreeMap<String, Vec<String>> {
        let Ok(keys) = self.plan.required() else {
            return BTreeMap::from([("entry".into(), vec![self.plan.operation.clone()])]);
        };
        let mut result = BTreeMap::new();
        for gap in &self.gaps {
            let from = keys.iter().position(|k| *k == gap.required).unwrap_or(0);
            let affected = keys[from..].iter().map(|s| s.to_string()).collect();
            result.insert(gap.required.clone(), affected);
        }
        result
    }
}
#[cfg(test)]
pub(crate) fn unsupported_cases() -> [(&'static str, &'static [&'static str]); 5] {
    [
        ("python", &["dynamic attribute", "rebound import"][..]),
        (
            "javascript",
            &["unobserved coercion", "unordered promise callbacks"],
        ),
        (
            "typescript",
            &["unverified erasure", "missing emitted module"],
        ),
        (
            "java",
            &["unresolved overload", "unobserved virtual dispatch"],
        ),
        (
            "rust",
            &[
                "unknown feature",
                "unresolved trait",
                "integer overflow",
                "panic before read",
            ],
        ),
    ]
}
