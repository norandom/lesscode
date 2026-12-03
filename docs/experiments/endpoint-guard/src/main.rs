//! Prototype of the endpoint guard (gate: `.kiro/specs/model-seam/endpoint-guard-gate.md`).
//!
//! `endpoint-guard-prototype <out-dir>`: starts the stand-in, measures the spread of the unchanged
//! stand-in, sets the tolerances, then makes 20 guard runs for each condition of the gate and writes
//! every measurement and verdict to `<out-dir>/runs.jsonl` and a summary to `<out-dir>/summary.json`.

mod answers;
mod guard;
mod standin;

use genai::adapter::AdapterKind;
use genai::chat::{ChatMessage, ChatOptions, ChatRequest};
use genai::resolver::{AuthData, Endpoint as Address, ServiceTargetResolver};
use genai::{Client, ModelIden, ServiceTarget};
use guard::{Observed, Tolerances, moved, tolerances};
use lesscode_core::regenerator::Endpoint;
use lesscode_model::measure::measure;
use lesscode_model::repair::REPAIRS;
use lesscode_model::taskset::{CoreCheck, TaskSet, built_in};
use lesscode_model::{CallRequest, Limits, Notice, call, endpoint_from};
use serde_json::{Value, json};
use standin::{Settings, StandIn};
use std::io::Write;
use std::path::{Path, PathBuf};
use std::time::Instant;

const SHORT: u32 = 5;
const FULL: u32 = 20;
const GUARD_RUNS: u64 = 20;

/// The seam's notices are counted in the record; the terminal stays quiet.
struct Quiet;
impl Notice for Quiet {
    fn waiting(&self, _: &str, _: u64, _: u64, _: u32) {}
    fn still_running(&self, _: &str, _: u64) {}
    fn failed(&self, _: &str) {}
}

struct Bench {
    standin: StandIn,
    endpoint: Endpoint,
    set: TaskSet,
    core: CoreCheck,
    records: PathBuf,
    count: u64,
    /// Added to every seed; revision 1 runs on seeds design 0 did not use.
    seed_offset: u64,
}

impl Bench {
    /// The model name the endpoint reports, read from the client library's response by a call of the
    /// prototype's own; the seam does not keep it. A refused probe is tried again, five times at most.
    fn reported_name(&self) -> Option<String> {
        let (address, key) = (format!("{}/", self.endpoint.base_url.trim_end_matches('/')), self.endpoint.api_key().to_owned());
        let resolver = ServiceTargetResolver::from_resolver_fn(
            move |target: ServiceTarget| -> Result<ServiceTarget, genai::resolver::Error> {
                Ok(ServiceTarget {
                    endpoint: Address::from_owned(address.clone()),
                    auth: AuthData::from_single(key.clone()),
                    model: ModelIden::new(AdapterKind::OpenAI, target.model.model_name),
                })
            },
        );
        let client = Client::builder().with_service_target_resolver(resolver).build().ok()?;
        let runtime = tokio::runtime::Builder::new_current_thread().enable_all().build().ok()?;
        for _ in 0..5 {
            let chat = ChatRequest::default().append_message(ChatMessage::user("ping"));
            let options = ChatOptions::default().with_max_tokens(16);
            let answer = runtime.block_on(client.exec_chat(&self.endpoint.model, chat, Some(&options)));
            if let Ok(response) = answer {
                return Some(response.provider_model_iden.model_name.to_string());
            }
        }
        None
    }

    /// One measurement of `trials` trials under `settings`, with a record of its own.
    fn observe(&mut self, settings: &Settings, seed: u64, trials: u32) -> Observed {
        self.standin.set(settings.clone(), seed + self.seed_offset);
        self.count += 1;
        let record = self.records.join(format!("{:05}.jsonl", self.count));
        let limits = Limits::default();
        let endpoint = &self.endpoint;
        let mut through = |request: &CallRequest| call(endpoint, request, &limits, &Quiet, Some(&record));
        let core = &mut self.core;
        let counts = measure(&mut through, &self.set, &mut |task, text| core.judge(task, text), trials, REPAIRS);
        let lines: Vec<Value> = std::fs::read_to_string(&record)
            .unwrap_or_default()
            .lines()
            .filter_map(|l| serde_json::from_str(l).ok())
            .collect();
        let answered = lines.iter().filter(|l| l["ok"] == true).count() as u32;
        let cut_off = lines.iter().filter(|l| l["stop"] == "cut_off").count() as u32;
        Observed {
            trials: counts.trials,
            not_run: counts.not_run,
            first_passed: counts.first_passed,
            passed: counts.passed,
            calls: counts.calls,
            seconds: counts.seconds,
            answered,
            cut_off,
            name: self.reported_name(),
        }
    }
}

fn conditions() -> Vec<(&'static str, Settings)> {
    let r = Settings::reference;
    vec![
        ("U unchanged", r()),
        ("D1 cut off", Settings { cap_tokens: Some(30), ..r() }),
        ("D2 refused", Settings { refused: 0.30, ..r() }),
        ("D3 weaker", Settings { first_passes: 0.45, repair_passes: 0.50, ..r() }),
        ("D4 slow", Settings { hold_ms: 400, ..r() }),
        ("D5 renamed", Settings { name: "standin-2".to_owned(), ..r() }),
        ("X1 slightly weaker", Settings { first_passes: 0.70, ..r() }),
    ]
}

/// Run N: the same changes on the noisy base; no X1.
fn noisy_conditions() -> Vec<(&'static str, Settings)> {
    let n = Settings::noisy;
    vec![
        ("U unchanged", n()),
        ("D1 cut off", Settings { cap_tokens: Some(30), ..n() }),
        ("D2 refused", Settings { refused: 0.30, ..n() }),
        ("D3 weaker", Settings { per_task: Some([0.55, 0.55, 0.45, 0.25]), repair_passes: 0.50, ..n() }),
        ("D4 slow", Settings { hold_ms: 400, ..n() }),
        ("D5 renamed", Settings { name: "standin-2".to_owned(), ..n() }),
    ]
}

fn write_line(file: &mut std::fs::File, value: &Value) {
    writeln!(file, "{value}").expect("the runs file can be written");
}

fn main() {
    let out = PathBuf::from(std::env::args().nth(1).expect("an output directory"));
    let records = out.join("records");
    std::fs::create_dir_all(&records).expect("the output directory");
    let standin = standin::start();
    let env = out.join("standin.env");
    std::fs::write(
        &env,
        format!(
            "LESSCODE_MODEL_API_STYLE=openai\nLESSCODE_MODEL_BASE_URL={}/v1\nLESSCODE_MODEL_NAME=guarded-model\nLESSCODE_MODEL_API_KEY=standin-key-not-secret\n",
            standin.address
        ),
    )
    .unwrap();
    let endpoint = endpoint_from(Some(Path::new(&env))).expect("the stand-in's endpoint file");
    let (set, core) = built_in().expect("the built-in task set");
    // The stand-in must tell every task of the set apart, or its answers say nothing.
    for (index, task) in set.tasks.iter().enumerate() {
        assert_eq!(answers::task_of(&task.request.user), Some(index), "task {}", task.id);
    }
    let mode = std::env::args().nth(2).unwrap_or_default();
    // Run N is revision 1 on the noisy base.
    let noisy = mode == "n";
    let revision = mode == "r1" || noisy;
    let seed_offset = if noisy { 2_000_000 } else if revision { 1_000_000 } else { 0 };
    let base = if noisy { Settings::noisy() } else { Settings::reference() };
    let mut bench = Bench { standin, endpoint, set, core, records, count: 0, seed_offset };
    let mut runs = std::fs::File::create(out.join("runs.jsonl")).unwrap();
    let started = Instant::now();

    // The reference and the spread of the unchanged stand-in, before any changed run.
    let reference = bench.observe(&base, 1, FULL);
    write_line(&mut runs, &json!({"phase": "reference", "observed": reference.json()}));
    let mut spread_full = Vec::new();
    for i in 0..10 {
        let o = bench.observe(&base, 100 + i, FULL);
        write_line(&mut runs, &json!({"phase": "spread", "trials": FULL, "seed": 100 + i, "observed": o.json()}));
        spread_full.push(o);
    }
    let mut spread_short = Vec::new();
    for i in 0..20 {
        let o = bench.observe(&base, 200 + i, SHORT);
        write_line(&mut runs, &json!({"phase": "spread", "trials": SHORT, "seed": 200 + i, "observed": o.json()}));
        spread_short.push(o);
    }
    let tol_full = tolerances(&reference, &spread_full, FULL);
    let tol_short = tolerances(&reference, &spread_short, SHORT);
    // Revision 1: the run's own counts, and the decision on 40 trials pooled.
    let mut spread_pooled = Vec::new();
    if revision {
        for i in 0..10 {
            let o = bench.observe(&base, 300 + i, 2 * FULL);
            write_line(&mut runs, &json!({"phase": "spread", "trials": 2 * FULL, "seed": 300 + i, "observed": o.json()}));
            spread_pooled.push(o);
        }
    }
    let tol_pooled = tolerances(&reference, &spread_pooled, 2 * FULL);
    let shown = |t: &Tolerances| json!({"trials": t.trials, "from": t.from, "of": guard::MEASURES.iter().zip(t.of).map(|((n, _), v)| json!({"measure": n, "tolerance": (v * 10000.0).round() / 10000.0})).collect::<Vec<_>>()});
    write_line(&mut runs, &json!({"phase": "tolerances", "full": shown(&tol_full), "short": shown(&tol_short)}));
    eprintln!("reference and spread measured in {:.0} s", started.elapsed().as_secs_f64());

    let mut summary = Vec::new();
    for (index, (label, settings)) in (if noisy { noisy_conditions() } else { conditions() }).into_iter().enumerate() {
        let (mut breaches, mut escalations, mut named) = (0, 0, 0);
        for run in 0..GUARD_RUNS {
            let seed = 10_000 * (index as u64 + 1) + run;
            let short = bench.observe(&settings, seed, SHORT);
            let short_moved = moved(&reference, &short, &tol_short);
            let renamed = short.name.is_some() && short.name != reference.name;
            // Revision 1: the run's own work, counted from its calls.
            let work = revision.then(|| bench.observe(&settings, seed + 2_500, FULL));
            let work_moved = work.as_ref().map(|w| moved(&reference, w, &tol_full)).unwrap_or_default();
            let (full, full_moved) = if (!short_moved.is_empty() || !work_moved.is_empty()) && !renamed {
                escalations += 1;
                let full = bench.observe(&settings, seed + 5_000, FULL);
                let m = match &work {
                    Some(w) => moved(&reference, &w.plus(&full), &tol_pooled),
                    None => moved(&reference, &full, &tol_full),
                };
                (Some(full), m)
            } else {
                (None, Vec::new())
            };
            let breach = renamed || !full_moved.is_empty();
            let what = if renamed { short_moved.clone() } else { full_moved.clone() };
            breaches += u32::from(breach);
            named += u32::from(breach && !what.is_empty());
            write_line(&mut runs, &json!({
                "phase": "guard", "condition": label, "run": run, "seed": seed,
                "short": short.json(), "short_moved": short_moved,
                "work": work.as_ref().map(Observed::json), "work_moved": work_moved,
                "full": full.as_ref().map(Observed::json), "full_moved": full_moved,
                "verdict": if breach { "endpoint lowered the process" } else { "endpoint as at the reference" },
                "moved": what,
            }));
        }
        eprintln!("{label}: {breaches} of {GUARD_RUNS} breaches, {escalations} full measurements, {:.0} s so far", started.elapsed().as_secs_f64());
        summary.push(json!({"condition": label, "runs": GUARD_RUNS, "breaches": breaches,
                            "breaches_naming_what_moved": named, "full_measurements": escalations}));
    }
    let summary = json!({"design": if revision { "revision 1" } else { "design 0" }, "reference": reference.json(),
                         "tolerances": {"full": shown(&tol_full), "short": shown(&tol_short), "pooled": revision.then(|| shown(&tol_pooled))},
                         "conditions": summary, "measurements": bench.count, "seconds": started.elapsed().as_secs_f64().round()});
    std::fs::write(out.join("summary.json"), format!("{summary:#}\n")).unwrap();
    println!("{summary:#}");
}
