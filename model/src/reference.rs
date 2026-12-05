//! The endpoint guard's reference file: one JSON file per integration point,
//! committed with the code (by default `.lesscode/endpoint/<point>.json`). It
//! holds a fingerprint of what the reference was measured on, the pooled
//! reference, every measurement of the spread and the tolerances that follow
//! from them, so each tolerance can be computed again from the file. The host
//! enters the fingerprint only as part of a hash; the key is never read.

use crate::client::host_of;
use crate::guard::{Observed, SIZES, Tolerances, pooled, tolerances};
use crate::record::utc;
use crate::taskset::TaskSet;
use lesscode_core::receipt::sha256_hex;
use lesscode_core::regenerator::Endpoint;
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use std::collections::BTreeMap;
use std::path::{Path, PathBuf};
use std::time::{SystemTime, UNIX_EPOCH};

pub const SCHEMA: &str = "lesscode-endpoint-reference-1";

/// The rule the tolerances follow, in the file's words.
pub const RULE: &str = "largest distance from the reference in the spread, plus 1/trials (shares) \
                        or 0.1 (relative); failure shares at least 2/trials; towards worse only";

/// The size of the reference measurements: the first measurement of an
/// adoption and the ten of the spread, counted as one.
pub const REFERENCE_SIZE: u32 = 20;

/// What a reference was measured on. `hash` covers the task set, the
/// check, the repairs, the model sent, the request style, the reasoning
/// level and the endpoint's host; the rest is stated in clear to say what
/// differs.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct Fingerprint {
    pub hash: String,
    /// The tasks alone: each one's id and request, in order.
    pub task_set_hash: String,
    pub task_set: String,
    pub check: String,
    pub tasks: usize,
    pub repairs: usize,
    pub model_sent: String,
    pub request_style: String,
    pub reasoning_level: Option<String>,
}

fn digest(value: &Value) -> String {
    format!("sha256:{}", sha256_hex(value.to_string().as_bytes()))
}

/// The fingerprint of a point's set and repairs on an endpoint. Line ends
/// of the requests are counted as `\n`, so a checkout on another platform
/// gives the same hash.
pub fn fingerprint(set: &TaskSet, repairs: usize, endpoint: &Endpoint) -> Fingerprint {
    let tasks: Vec<Value> = set
        .tasks
        .iter()
        .map(|task| {
            let mut request = task.request.clone();
            request.system = request.system.replace("\r\n", "\n");
            request.user = request.user.replace("\r\n", "\n");
            json!({"id": task.id, "request": request})
        })
        .collect();
    let task_set_hash = digest(&json!(tasks));
    let hash = digest(&json!({
        "task_set": task_set_hash, "check": set.check_name, "repairs": repairs,
        "model_sent": endpoint.model, "request_style": endpoint.style,
        "reasoning_level": endpoint.reasoning, "host": host_of(endpoint),
    }));
    Fingerprint {
        hash,
        task_set_hash,
        task_set: set.name.clone(),
        check: set.check_name.clone(),
        tasks: set.tasks.len(),
        repairs,
        model_sent: endpoint.model.clone(),
        request_style: endpoint.style.clone(),
        reasoning_level: endpoint.reasoning.clone(),
    }
}

impl Fingerprint {
    /// The first part in which `now` differs from this reference's
    /// fingerprint, in words; `None` when they are the same.
    pub fn differs(&self, now: &Fingerprint) -> Option<String> {
        let changed = |part: &str, before: &dyn std::fmt::Debug, after: &dyn std::fmt::Debug| {
            Some(format!(
                "the {part} changed (reference {before:?}, now {after:?})"
            ))
        };
        if self.task_set_hash != now.task_set_hash {
            Some("the task set changed".to_owned())
        } else if self.check != now.check {
            changed("check", &self.check, &now.check)
        } else if self.repairs != now.repairs {
            changed("number of repairs", &self.repairs, &now.repairs)
        } else if self.model_sent != now.model_sent {
            changed("model sent", &self.model_sent, &now.model_sent)
        } else if self.request_style != now.request_style {
            changed("request style", &self.request_style, &now.request_style)
        } else if self.reasoning_level != now.reasoning_level {
            changed(
                "reasoning level",
                &self.reasoning_level,
                &now.reasoning_level,
            )
        } else if self.hash != now.hash {
            Some("the endpoint's host changed".to_owned())
        } else {
            None
        }
    }
}

/// A point's reference: the measurements of its adoption by size (20 of 5
/// trials; 11 of 20, the first one the reference measurement; 10 of 40),
/// their pooled reference and the tolerances that follow.
#[derive(Debug, Clone, PartialEq)]
pub struct Reference {
    pub point: String,
    pub adopted_utc: String,
    pub tool: String,
    pub fingerprint: Fingerprint,
    pub spread: BTreeMap<u32, Vec<Observed>>,
    pub reference: Observed,
    pub tolerances: Vec<Tolerances>,
}

/// The pooled reference and the tolerances for each size, by the rule. At
/// 20 trials the tolerances come from the ten measurements after the first.
pub fn from_spread(spread: &BTreeMap<u32, Vec<Observed>>) -> (Observed, Vec<Tolerances>) {
    let of = |size: u32| spread.get(&size).map_or(&[][..], Vec::as_slice);
    let reference = pooled(of(REFERENCE_SIZE));
    let all = SIZES.map(|size| {
        let measured = of(size);
        let others = match size {
            REFERENCE_SIZE => measured.get(1..).unwrap_or_default(),
            _ => measured,
        };
        tolerances(&reference, others, size)
    });
    (reference, all.to_vec())
}

impl Reference {
    pub fn new(
        point: &str,
        fingerprint: Fingerprint,
        spread: BTreeMap<u32, Vec<Observed>>,
    ) -> Self {
        let (reference, tolerances) = from_spread(&spread);
        let now = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .map_or(0, |d| d.as_secs());
        Reference {
            point: point.to_owned(),
            adopted_utc: utc(now),
            tool: format!("lesscode-model {}", env!("CARGO_PKG_VERSION")),
            fingerprint,
            spread,
            reference,
            tolerances,
        }
    }

    /// The file's form.
    pub fn json(&self) -> Value {
        let tolerances: serde_json::Map<String, Value> = self
            .tolerances
            .iter()
            .map(|t| {
                (
                    t.trials.to_string(),
                    json!({"of": t.of.map(number), "from": t.from}),
                )
            })
            .collect();
        json!({
            "schema": SCHEMA, "point": self.point, "adopted_utc": self.adopted_utc,
            "tool": self.tool, "fingerprint": self.fingerprint,
            "reference": summary(&self.reference), "spread": self.spread,
            "tolerances": tolerances, "rule": RULE,
        })
    }
}

/// A number, or "infinite" where JSON has none.
pub fn number(value: f64) -> Value {
    match value.is_finite() {
        true => json!(value),
        false => json!("infinite"),
    }
}

fn number_in(value: &Value) -> Option<f64> {
    value
        .as_f64()
        .or((value == "infinite").then_some(f64::INFINITY))
}

/// The pooled reference as the file states it: its counts, its median
/// seconds per answered call and the names reported.
pub fn summary(reference: &Observed) -> Value {
    json!({
        "trials": reference.trials, "not_run": reference.not_run,
        "first_passed": reference.first_passed, "passed": reference.passed,
        "calls": reference.calls, "answered": reference.answered, "cut_off": reference.cut_off,
        "median_call_seconds": number(reference.values()[5]), "reported": reference.reported,
    })
}

/// Whether a stated value is the computed one: equal text, or numbers that
/// agree to rounding.
fn same(stated: &Value, computed: &Value) -> bool {
    match (stated, computed) {
        (Value::Array(left), Value::Array(right)) => {
            left.len() == right.len() && left.iter().zip(right).all(|(l, r)| same(l, r))
        }
        (Value::Object(left), Value::Object(right)) => {
            left.len() == right.len()
                && left
                    .iter()
                    .all(|(k, l)| right.get(k).is_some_and(|r| same(l, r)))
        }
        _ => match (number_in(stated), number_in(computed)) {
            (Some(l), Some(r)) => l == r || (l - r).abs() <= 1e-9 * l.abs().max(1.0),
            _ => stated == computed,
        },
    }
}

fn parsed<T: serde::de::DeserializeOwned>(value: &Value, key: &str) -> Result<T, String> {
    let field = value.get(key).ok_or_else(|| format!("it has no {key}"))?;
    serde_json::from_value(field.clone()).map_err(|problem| format!("{key}: {problem}"))
}

/// The reference in a file's text. Refused: another form, a missing part,
/// and a stated reference or tolerances that do not follow from the spread.
pub fn parse(text: &str) -> Result<Reference, String> {
    let value: Value = serde_json::from_str(text).map_err(|p| format!("it is not JSON: {p}"))?;
    if value["schema"] != SCHEMA {
        return Err(format!("its form is {}, not {SCHEMA}", value["schema"]));
    }
    let spread: BTreeMap<u32, Vec<Observed>> = parsed(&value, "spread")?;
    if spread.get(&REFERENCE_SIZE).is_none_or(Vec::is_empty) {
        return Err(format!(
            "its spread holds no measurement of {REFERENCE_SIZE} trials"
        ));
    }
    let (reference, tolerances) = from_spread(&spread);
    let read = Reference {
        point: parsed(&value, "point")?,
        adopted_utc: parsed(&value, "adopted_utc")?,
        tool: parsed(&value, "tool")?,
        fingerprint: parsed(&value, "fingerprint")?,
        spread,
        reference,
        tolerances,
    };
    if !same(&value["reference"], &summary(&read.reference)) {
        return Err("its reference does not follow from its spread".to_owned());
    }
    let computed = read.json();
    for size in SIZES.map(|size| size.to_string()) {
        let (stated, follows) = (&value["tolerances"][&size], &computed["tolerances"][&size]);
        if !same(stated, follows) {
            return Err(format!(
                "its tolerances for {size} trials do not follow from its spread: stated {stated}, \
                 computed {follows}"
            ));
        }
    }
    Ok(read)
}

/// Where a point's reference is kept in the project.
pub fn default_path(point: &str) -> PathBuf {
    Path::new(".lesscode")
        .join("endpoint")
        .join(format!("{point}.json"))
}

/// The reference in `path`; `None` when there is no such file. The error
/// names the file and says why it cannot be used.
pub fn read(path: &Path) -> Result<Option<Reference>, String> {
    let text = match std::fs::read_to_string(path) {
        Err(problem) if problem.kind() == std::io::ErrorKind::NotFound => return Ok(None),
        read => {
            read.map_err(|problem| format!("the reference file {}: {problem}", path.display()))?
        }
    };
    parse(&text).map(Some).map_err(|problem| {
        format!(
            "the reference file {} cannot be used: {problem}",
            path.display()
        )
    })
}

/// Writes the reference to `path`, making its directory.
pub fn write(path: &Path, reference: &Reference) -> std::io::Result<()> {
    if let Some(directory) = path.parent().filter(|d| !d.as_os_str().is_empty()) {
        std::fs::create_dir_all(directory)?;
    }
    std::fs::write(path, format!("{:#}\n", reference.json()))
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::request::CallRequest;
    use crate::taskset::Task;

    const KEY: &str = "reference-test-key-never-in-the-file";

    fn task(id: &str, user: &str) -> Task {
        Task {
            id: id.to_owned(),
            request: CallRequest {
                purpose: format!("measure {id}"),
                system: "Rewrite the module.".to_owned(),
                user: user.to_owned(),
                max_output_tokens: 8000,
                temperature: None,
                structure: None,
            },
        }
    }

    fn set() -> TaskSet {
        TaskSet {
            name: "two".to_owned(),
            check_name: "the check".to_owned(),
            tasks: vec![task("a", "Task a."), task("b", "Task b.")],
        }
    }

    fn endpoint() -> Endpoint {
        let mut endpoint = Endpoint::new("openai", "private-host.example:8443/v1", "model-x", KEY);
        endpoint.reasoning = Some("high".to_owned());
        endpoint
    }

    fn measurement(trials: u32, first: u32, seconds: f64) -> Observed {
        Observed {
            trials,
            not_run: 0,
            first_passed: first,
            passed: trials,
            calls: trials,
            answered: trials,
            cut_off: 0,
            call_seconds: vec![seconds; trials as usize],
            reported: vec!["model-x-1".to_owned()],
        }
    }

    fn adopted() -> Reference {
        let mut spread = BTreeMap::new();
        spread.insert(
            5,
            (0..20).map(|i| measurement(5, 3 + i % 3, 0.04)).collect(),
        );
        spread.insert(
            20,
            (0..11).map(|i| measurement(20, 15 + i % 5, 0.05)).collect(),
        );
        spread.insert(
            40,
            (0..10).map(|i| measurement(40, 34 + i % 6, 0.06)).collect(),
        );
        Reference::new("built-in", fingerprint(&set(), 2, &endpoint()), spread)
    }

    fn scratch(name: &str) -> PathBuf {
        std::env::temp_dir().join(format!(
            "lesscode-model-reference-{name}-{}",
            std::process::id()
        ))
    }

    #[test]
    fn a_written_file_reads_back_equal() {
        let reference = adopted();
        assert_eq!(reference.reference.trials, 220);
        let from: Vec<usize> = reference.tolerances.iter().map(|t| t.from).collect();
        assert_eq!(from, [20, 10, 10], "at 20 trials, the ten after the first");
        let directory = scratch("written");
        let path = directory
            .join(".lesscode")
            .join("endpoint")
            .join("built-in.json");
        write(&path, &reference).unwrap();
        let read_back = read(&path);
        let _ = std::fs::remove_dir_all(&directory);
        assert_eq!(read_back, Ok(Some(reference)));
        assert_eq!(read(&scratch("no-such-file.json")), Ok(None));
    }

    #[test]
    fn each_part_of_the_fingerprint_changes_the_hash() {
        let base = fingerprint(&set(), 2, &endpoint());
        assert_eq!(base, fingerprint(&set(), 2, &endpoint()));
        let mut changed = Vec::new();
        let mut text = set();
        text.tasks[1].request.user = "Task b, reworded.".to_owned();
        changed.push(fingerprint(&text, 2, &endpoint()));
        let mut id = set();
        id.tasks[0].id = "a2".to_owned();
        changed.push(fingerprint(&id, 2, &endpoint()));
        let mut order = set();
        order.tasks.reverse();
        changed.push(fingerprint(&order, 2, &endpoint()));
        let mut check = set();
        check.check_name = "another check".to_owned();
        changed.push(fingerprint(&check, 2, &endpoint()));
        changed.push(fingerprint(&set(), 3, &endpoint()));
        let mut model = endpoint();
        model.model = "model-y".to_owned();
        changed.push(fingerprint(&set(), 2, &model));
        let mut style = endpoint();
        style.style = "anthropic".to_owned();
        changed.push(fingerprint(&set(), 2, &style));
        let mut level = endpoint();
        level.reasoning = None;
        changed.push(fingerprint(&set(), 2, &level));
        let host = Endpoint::new("openai", "another-host.example:8443/v1", "model-x", KEY);
        let mut host = host;
        host.reasoning = Some("high".to_owned());
        changed.push(fingerprint(&set(), 2, &host));
        for (part, now) in changed.iter().enumerate() {
            assert_ne!(now.hash, base.hash, "part {part}");
            assert!(base.differs(now).is_some(), "part {part}");
        }
        // The name of the set and the key are not parts of it.
        let mut renamed = set();
        renamed.name = "the same tasks from another directory".to_owned();
        assert_eq!(fingerprint(&renamed, 2, &endpoint()).hash, base.hash);
        let other_key = Endpoint::new("openai", "private-host.example:8443/v1", "model-x", "k2");
        let mut other_key = other_key;
        other_key.reasoning = Some("high".to_owned());
        assert_eq!(fingerprint(&set(), 2, &other_key).hash, base.hash);
        // Line ends do not count.
        let mut crlf = set();
        crlf.tasks[0].request.user = "Task a.\r\n".to_owned();
        let mut lf = set();
        lf.tasks[0].request.user = "Task a.\n".to_owned();
        assert_eq!(
            fingerprint(&crlf, 2, &endpoint()),
            fingerprint(&lf, 2, &endpoint())
        );
    }

    #[test]
    fn what_differs_is_named() {
        let base = fingerprint(&set(), 2, &endpoint());
        assert_eq!(base.differs(&base), None);
        let mut text = set();
        text.tasks[0].request.user = "Task a, reworded.".to_owned();
        let said = base.differs(&fingerprint(&text, 2, &endpoint())).unwrap();
        assert_eq!(said, "the task set changed");
        let mut model = endpoint();
        model.model = "model-y".to_owned();
        let said = base.differs(&fingerprint(&set(), 2, &model)).unwrap();
        assert_eq!(
            said,
            "the model sent changed (reference \"model-x\", now \"model-y\")"
        );
        let mut host = Endpoint::new("openai", "another-host.example/v1", "model-x", KEY);
        host.reasoning = Some("high".to_owned());
        let said = base.differs(&fingerprint(&set(), 2, &host)).unwrap();
        assert_eq!(said, "the endpoint's host changed");
    }

    #[test]
    fn a_file_with_altered_tolerances_is_refused() {
        let text = format!("{:#}", adopted().json());
        assert!(parse(&text).is_ok());

        let mut altered: Value = serde_json::from_str(&text).unwrap();
        let first = altered["tolerances"]["20"]["of"][0].as_f64().unwrap();
        altered["tolerances"]["20"]["of"][0] = json!(first + 0.1);
        let refused = parse(&altered.to_string()).unwrap_err();
        assert!(
            refused.contains("tolerances for 20 trials do not follow"),
            "{refused}"
        );

        let mut from: Value = serde_json::from_str(&text).unwrap();
        from["tolerances"]["5"]["from"] = json!(19);
        assert!(parse(&from.to_string()).is_err());

        let mut reference: Value = serde_json::from_str(&text).unwrap();
        reference["reference"]["first_passed"] = json!(219);
        let refused = parse(&reference.to_string()).unwrap_err();
        assert!(refused.contains("reference does not follow"), "{refused}");

        let mut spread: Value = serde_json::from_str(&text).unwrap();
        spread["spread"]["40"][0]["first_passed"] = json!(1);
        assert!(
            parse(&spread.to_string()).is_err(),
            "a spread that does not give the tolerances"
        );

        let mut form: Value = serde_json::from_str(&text).unwrap();
        form["schema"] = json!("lesscode-endpoint-reference-2");
        assert!(parse(&form.to_string()).unwrap_err().contains("form"));
        assert!(parse("not a reference").unwrap_err().contains("not JSON"));
    }

    #[test]
    fn neither_the_host_nor_the_key_appears_in_the_file() {
        let directory = scratch("no-host");
        let path = directory.join("built-in.json");
        write(&path, &adopted()).unwrap();
        let text = std::fs::read_to_string(&path).unwrap();
        let _ = std::fs::remove_dir_all(&directory);
        assert!(!text.contains("private-host"), "{text}");
        assert!(!text.contains(KEY), "{text}");
        assert!(text.contains("\"model_sent\": \"model-x\""), "{text}");
        assert!(text.contains(SCHEMA));
    }
}
