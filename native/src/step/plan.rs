//! `step plan`: where a small step would help most. Per function of the
//! configured files: planted faults the tests notice and do not notice,
//! state writes, size, and for functions with no noticed fault what they
//! reach out to. Faults run in copies; the source tree is only read.

use super::functions::{FileFunctions, Tally, OUTSIDE};
use super::plan_page::PlanWatch;
use super::plan_show::{begin, PageArgs, Showing};
use super::preflight::Preflight;
use crate::adapter_traits::FrameSpec;
use crate::adapters::driver::analysis::{analyse, outside_frame};
use crate::adapters::driver::cli::emit_json;
use crate::adapters::driver::config::RunConfig;
use crate::adapters::driver::pack::Pack;
use crate::adapters::driver::registry::embedded;
use crate::adapters::driver::run_command::{run_run, RunArgs};
use crate::adapters::driver::source::SourceSet;
use crate::adapters::driver::Kind;
use crate::adapters::trial_thresholds;
use crate::dashboard::watch::Watching;
use serde::Serialize;
use serde_json::{json, Value};
use std::path::PathBuf;
use std::sync::Arc;

/// Arguments of `step plan`.
#[derive(clap::Args, Clone, Debug)]
pub struct PlanArgs {
    /// A run configuration as for `deconvolute run`: files, test paths, commands.
    #[arg(long)]
    pub config: Option<PathBuf>,
    /// A committed step with an observer reviewed on its base.
    #[arg(long, required_unless_present = "config", conflicts_with_all = ["config", "frame_spec"])]
    pub declaration: Option<String>,
    /// Absolute path of the pinned Z3 executable for a reviewed step.
    #[arg(long, requires = "declaration")]
    pub solver_path: Option<PathBuf>,
    /// Refresh the plan on an original-source, tests-only commit after this refusal.
    #[arg(long, requires = "declaration")]
    pub protect_refusal: Option<String>,
    /// Smaller JSON input array to replay alongside the original witness.
    #[arg(long, requires = "protect_refusal")]
    pub minimized_input: Option<String>,
    /// Root of the declared project.
    #[arg(long, default_value = ".")]
    pub repo: PathBuf,
    /// Where the working copies and reusable outcomes are kept; outside the source root.
    #[arg(long)]
    pub work: PathBuf,
    /// A frame specification; state writes it does not allow are counted.
    #[arg(long)]
    pub frame_spec: Option<PathBuf>,
    /// Copies to run at once; the configuration's value when absent.
    #[arg(long)]
    pub workers: Option<usize>,
    /// Where to write the plan.
    #[arg(long)]
    pub out: PathBuf,
    #[command(flatten)]
    pub show: PageArgs,
    /// Who is told what happens in the run, if anyone; set by `show`.
    #[arg(skip)]
    pub watch: Option<Arc<PlanWatch>>,
}

/// What a function with no noticed fault reaches out to.
#[derive(Serialize)]
struct ReachesOut {
    calls: Vec<String>,
    /// `line N: text` of each state write.
    state_writes: Vec<String>,
}

#[derive(Serialize)]
struct Row {
    file: String,
    function: String,
    #[serde(flatten)]
    faults: Tally,
    tokens: usize,
    state_writes: usize,
    /// State writes the frame specification does not allow; absent without one.
    #[serde(skip_serializing_if = "Option::is_none")]
    outside_frame: Option<usize>,
    /// Faults were planted in it and the tests noticed none.
    unprotected: bool,
    #[serde(skip_serializing_if = "Option::is_none")]
    reaches_out: Option<ReachesOut>,
}

#[derive(Serialize)]
struct Plan {
    receipt: &'static str,
    run: String,
    incomplete: bool,
    #[serde(skip_serializing_if = "Option::is_none")]
    obligation: Option<Value>,
    #[serde(skip_serializing_if = "Option::is_none")]
    preflight: Option<Preflight>,
    /// Ranked by unnoticed faults, most first.
    functions: Vec<Row>,
}

/// Scope of the reviewed v1 comparison. No result or local tool state belongs here.
pub(super) fn required(baseline: &str, pairs: Vec<Value>) -> Value {
    use crate::adapters::driver::solver::{QUERY_SECONDS, Z3_SHA256, Z3_VERSION};
    json!({
        "schema":"step-obligation-v1", "adapter":trial_thresholds::ID,
        "required":true, "baseline_sha256":baseline, "pairs":pairs,
        "domain":trial_thresholds::domain(),
        "controls":["repeat baseline","equivalent change","planted difference"],
        "solver":{"version":Z3_VERSION,"sha256":Z3_SHA256,"query_seconds":QUERY_SECONDS},
        "arm_seconds":600
    })
}

/// The faults of a run receipt for one file, as position and class.
fn faults_of<'a>(run: &'a Value, file: &str) -> Vec<((usize, usize), &'a str)> {
    let number = |v: &Value| v.as_u64().unwrap_or(0) as usize;
    let mutants = run["mutants"].as_array().map(Vec::as_slice).unwrap_or(&[]);
    let of_file = mutants.iter().filter(|m| m["site"]["file"] == file);
    of_file
        .map(|m| {
            let at = (
                number(&m["site"]["start_line"]),
                number(&m["site"]["start_column"]),
            );
            (at, m["class"].as_str().unwrap_or(""))
        })
        .collect()
}

fn rows_of(
    pack: &Pack,
    file: &str,
    text: &str,
    run: &Value,
    frame: Option<&FrameSpec>,
) -> Result<Vec<Row>, String> {
    let functions = FileFunctions::read(pack, file, text)?;
    let analysis = analyse(pack, file, text)?;
    let writes: Vec<_> = analysis
        .sites
        .iter()
        .filter(|s| s.kind == Kind::StateWrite)
        .map(|s| (functions.owner((s.start_line, s.start_column)), s))
        .collect();
    let table = functions.tally(faults_of(run, file));
    let mut sizes = functions.sizes();
    if table.contains_key(OUTSIDE) {
        sizes.insert(OUTSIDE, 0);
    }
    let row = |(name, tokens): (&str, usize)| {
        let faults = table.get(name).copied().unwrap_or_default();
        let own: Vec<_> = writes.iter().filter(|(owner, _)| *owner == name).collect();
        let labels: Vec<String> = own
            .iter()
            .map(|(_, s)| format!("{file}:{}", s.start_line))
            .collect();
        let planted = faults.noticed + faults.unnoticed + faults.other;
        let unprotected = faults.noticed == 0 && planted > 0;
        let line = |s: &str| s.lines().next().unwrap_or("").trim().to_owned();
        let reaches_out = unprotected.then(|| ReachesOut {
            calls: functions
                .calls_in(name)
                .into_iter()
                .map(str::to_owned)
                .collect(),
            state_writes: own
                .iter()
                .map(|(_, s)| format!("line {}: {}", s.start_line, line(&s.text)))
                .collect(),
        });
        Row {
            file: file.to_owned(),
            function: name.to_owned(),
            faults,
            tokens,
            state_writes: own.len(),
            outside_frame: frame.map(|spec| outside_frame(&labels, spec).len()),
            unprotected,
            reaches_out,
        }
    };
    Ok(sizes.into_iter().map(row).collect())
}

/// For a function with no noticed fault: its file, its name and what it calls.
fn reaching(row: &Row) -> Option<(&str, &str, &[String])> {
    let calls = row.reaches_out.as_ref()?.calls.as_slice();
    Some((row.file.as_str(), row.function.as_str(), calls))
}

fn print(plan: &Plan) {
    println!(
        "{:<44} {:>8} {:>10} {:>18} {:>7}",
        "function", "noticed", "unnoticed", "syntax tree leaves", "writes"
    );
    for row in &plan.functions {
        let planted = row.faults.noticed + row.faults.unnoticed + row.faults.other;
        let mark = match (row.unprotected, planted) {
            (true, _) => "  no fault noticed",
            (false, 0) => "  no fault planted",
            _ => "",
        };
        let name = format!("{}: {}", row.file, row.function);
        println!(
            "{:<44} {:>8} {:>10} {:>18} {:>7}{mark}",
            name, row.faults.noticed, row.faults.unnoticed, row.tokens, row.state_writes
        );
    }
}

/// The fault run of the plan, told to whoever shows it while it happens.
fn fault_run(args: &PlanArgs, out: PathBuf) -> Result<u8, String> {
    let _listening = args.watch.clone().map(|watch| Watching::begin(watch));
    run_run(RunArgs {
        config: args.config.clone().ok_or("missing plan configuration")?,
        work: args.work.clone(),
        workers: args.workers,
        annotations: None,
        no_reuse: false,
        only: Vec::new(),
        out,
    })
}

/// Exit 0 when the plan is complete, 2 when faults of the run have no
/// class or required preflight is incomplete. Bad input or a void run exits 3.
pub fn run_plan(mut args: PlanArgs) -> Result<u8, String> {
    if super::review_anchor::required() && args.declaration.is_some() {
        return super::attempt::concrete::plan(&args);
    }
    let obligation = args
        .declaration
        .clone()
        .map(|path| super::obligation::prepare(&mut args, &path))
        .transpose()?;
    let config = RunConfig::read(args.config.as_deref().ok_or("missing plan configuration")?)?;
    let pack = embedded(&config.language).map_err(|e| e.to_string())?;
    let showing = begin(&args, &config, pack)?;
    if let Some(showing) = &showing {
        args.watch = Some(showing.watch());
    }
    let ran = plan(&args, &config, pack, obligation).and_then(|code| {
        if args.declaration.is_some() {
            super::obligation::remember(&args)?;
        }
        Ok(code)
    });
    if let (Err(why), Some(watch)) = (&ran, &args.watch) {
        watch.failed(why);
    }
    showing.into_iter().for_each(Showing::end);
    ran
}

fn plan(
    args: &PlanArgs,
    config: &RunConfig,
    pack: &Pack,
    obligation: Option<Value>,
) -> Result<u8, String> {
    let frame: Option<FrameSpec> = match &args.frame_spec {
        Some(path) => {
            let bytes = std::fs::read(path)
                .map_err(|e| format!("Cannot read frame spec {}: {e}", path.display()))?;
            Some(serde_json::from_slice(&bytes).map_err(|e| format!("Invalid frame spec: {e}"))?)
        }
        None => None,
    };
    let run_path = args.work.join("plan-run.json");
    let preflight = obligation.as_ref().map(|o| Preflight::check(args, o));
    let pending = obligation.as_ref().is_some_and(|o| {
        o["effects"].is_null() || !matches!(preflight, Some(Preflight::Verified { .. }))
    });
    let ordinary = fault_run(args, run_path.clone())?;
    let code = if pending { 2 } else { ordinary };
    let bytes = std::fs::read(&run_path).map_err(|e| format!("{}: {e}", run_path.display()))?;
    let run: Value = serde_json::from_slice(&bytes).map_err(|e| e.to_string())?;
    let source = SourceSet {
        root: config.source_root.clone(),
        files: config.files.clone(),
        test_paths: config.test_paths.clone(),
    };
    let mut functions = Vec::new();
    for file in &config.files {
        let text = source.raw(file)?;
        functions.extend(rows_of(pack, file, &text, &run, frame.as_ref())?);
    }
    functions.sort_by(|a, b| {
        let key = |r: &Row| (std::cmp::Reverse(r.faults.unnoticed), r.faults.noticed);
        key(a).cmp(&key(b))
    });
    if let Some(watch) = &args.watch {
        watch.close(functions.iter().filter_map(reaching), code, pending);
    }
    let plan = Plan {
        receipt: if obligation.is_some() {
            "step-plan-v2"
        } else {
            "step-plan-v1"
        },
        obligation,
        preflight,
        run: run_path.to_string_lossy().replace('\\', "/"),
        incomplete: code != 0,
        functions,
    };
    print(&plan);
    emit_json(&plan, Some(&args.out))?;
    Ok(code)
}
