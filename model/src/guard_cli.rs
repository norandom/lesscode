//! The commands `guard adopt` and `guard check` of `lesscode-model` (spec
//! `model-seam`, Requirement 11): adopting a point's reference, and holding
//! an endpoint against it.

use crate::{options, usage, whole};
use lesscode_core::regenerator::Endpoint;
use lesscode_model::guard::{Measure, Observed, TrialCounts, shown};
use lesscode_model::guard_run::{Caller, MAX_CALLS, Point, adopt, check};
use lesscode_model::protocol::{EXIT_FAILED, EXIT_USAGE};
use lesscode_model::reference::{self, Reference};
use lesscode_model::repair::REPAIRS;
use lesscode_model::taskset::{CoreCheck, Scratch, Task, TaskSet, built_in, load};
use lesscode_model::{Notice, Terminal, endpoint_from};
use std::path::{Path, PathBuf};
use std::process::ExitCode;

/// What both commands are given: the endpoint, the point, its task set and
/// check, and the reference file.
struct Asked {
    endpoint: Endpoint,
    point: String,
    set: TaskSet,
    core: CoreCheck,
    reference: PathBuf,
}

const COMMON: [&str; 4] = ["--endpoint-env", "--point", "--task-set", "--reference"];

/// The options both commands take, and the values of `more` in their order.
fn asked(args: &[String], more: &[&str]) -> Result<(Asked, Vec<Option<String>>), ExitCode> {
    let names: Vec<&str> = COMMON.iter().chain(more).copied().collect();
    let values = options(args, &names).map_err(|problem| usage(&problem))?;
    let point = values[1]
        .clone()
        .ok_or_else(|| usage("--point NAME is needed"))?;
    if point.is_empty() || point.starts_with('.') || point.contains(['/', '\\']) {
        return Err(usage(&format!(
            "--point names a point, not a path: {point}"
        )));
    }
    let endpoint = endpoint_from(values[0].as_deref().map(Path::new)).map_err(|error| {
        Terminal.failed(&error.reason());
        ExitCode::from(EXIT_USAGE)
    })?;
    let loaded = match &values[2] {
        Some(dir) => Scratch::new().and_then(|scratch| load(Path::new(dir), dir, scratch)),
        None => built_in(),
    };
    let (set, core) =
        loaded.map_err(|problem| usage(&format!("the task set cannot be used: {problem}")))?;
    let reference = values[3]
        .clone()
        .map_or_else(|| reference::default_path(&point), PathBuf::from);
    let asked = Asked {
        endpoint,
        point,
        set,
        core,
        reference,
    };
    Ok((asked, values[COMMON.len()..].to_vec()))
}

fn tolerance_lines(adopted: &Reference) -> Vec<String> {
    adopted
        .tolerances
        .iter()
        .map(|rule| {
            let each: Vec<String> = Measure::ALL
                .iter()
                .zip(rule.of)
                .map(|(measure, tolerance)| format!("{} {}", measure.words(), shown(tolerance)))
                .collect();
            format!(
                "tolerances for {} trials, from {} measurements: {}",
                rule.trials,
                rule.from,
                each.join(", ")
            )
        })
        .collect()
}

/// `guard adopt`: the reference and the spread of an unchanged endpoint,
/// written to the reference file and nowhere else in the project.
pub fn adopt_command(args: &[String]) -> ExitCode {
    let (mut asked, more) = match asked(args, &["--records", "--max-calls"]) {
        Ok(asked) => asked,
        Err(code) => return code,
    };
    let max_calls = whole("--max-calls", more[1].as_ref(), u64::from(MAX_CALLS)).and_then(|n| {
        u32::try_from(n)
            .ok()
            .filter(|n| *n > 0)
            .ok_or_else(|| "--max-calls needs a number from 1".to_owned())
    });
    let max_calls = match max_calls {
        Ok(max_calls) => max_calls,
        Err(problem) => return usage(&problem),
    };
    // Without --records the records go to a temporary directory.
    let scratch = match more[0] {
        Some(_) => None,
        None => match Scratch::new() {
            Ok(scratch) => Some(scratch),
            Err(problem) => return usage(&format!("a temporary directory is needed: {problem}")),
        },
    };
    let records = more[0].as_ref().map_or_else(
        || {
            scratch
                .as_ref()
                .map_or_else(PathBuf::new, |s| s.dir().join("records"))
        },
        PathBuf::from,
    );
    let tell = |line: &str| println!("{line}");
    let mut caller = Caller::new(&asked.endpoint, &Terminal, &tell);
    let core = &mut asked.core;
    let mut judge = |task: &Task, text: &str| core.judge(task, text);
    let mut point = Point {
        name: &asked.point,
        set: &asked.set,
        check: &mut judge,
        repairs: REPAIRS,
    };
    let adopted = match adopt(&mut caller, &mut point, &records, max_calls) {
        Ok(adopted) => adopted,
        Err(problem) => {
            eprintln!("lesscode-model: no reference is written: {problem}");
            return ExitCode::from(EXIT_FAILED);
        }
    };
    if let Err(problem) = reference::write(&asked.reference, &adopted) {
        eprintln!(
            "lesscode-model: {} cannot be written: {problem}",
            asked.reference.display()
        );
        return ExitCode::from(EXIT_USAGE);
    }
    println!("{}", tolerance_lines(&adopted).join("\n"));
    println!("reference written to {}", asked.reference.display());
    if scratch.is_none() {
        println!("records of the calls in {}", records.display());
    }
    ExitCode::SUCCESS
}

/// The counts and the record of a run already made, both or neither.
fn run_of(
    counts: &Option<String>,
    record: &Option<String>,
) -> Result<Option<(TrialCounts, PathBuf)>, String> {
    let (counts, record) = match (counts, record) {
        (Some(counts), Some(record)) => (counts, PathBuf::from(record)),
        (None, None) => return Ok(None),
        _ => return Err("--run-counts and --run-record go together".to_owned()),
    };
    let read: TrialCounts = std::fs::read_to_string(counts)
        .map_err(|problem| problem.to_string())
        .and_then(|text| serde_json::from_str(&text).map_err(|problem| problem.to_string()))
        .map_err(|problem| format!("the run's counts {counts} cannot be used: {problem}"))?;
    if !record.is_file() {
        return Err(format!(
            "the run's record {} is not a file",
            record.display()
        ));
    }
    Observed::from_record(&read, &record)
        .map_err(|problem| format!("the run's record cannot be read: {problem}"))?;
    Ok(Some((read, record)))
}

/// `guard check`: one short check, the counts of a run already made when
/// given, a full measurement when something moved, and the verdict. Writes
/// nothing in the project except `--out`.
pub fn check_command(args: &[String]) -> ExitCode {
    let (mut asked, more) = match asked(args, &["--run-counts", "--run-record", "--out"]) {
        Ok(asked) => asked,
        Err(code) => return code,
    };
    let run = match run_of(&more[0], &more[1]) {
        Ok(run) => run,
        Err(problem) => return usage(&problem),
    };
    if let Err(problem) = reference::read(&asked.reference) {
        eprintln!("lesscode-model: {problem}");
        return ExitCode::from(EXIT_USAGE);
    }
    let tell = |_: &str| {};
    let mut caller = Caller::new(&asked.endpoint, &Terminal, &tell);
    let core = &mut asked.core;
    let mut judge = |task: &Task, text: &str| core.judge(task, text);
    let mut point = Point {
        name: &asked.point,
        set: &asked.set,
        check: &mut judge,
        repairs: REPAIRS,
    };
    let run = run
        .as_ref()
        .map(|(counts, record)| (counts, record.as_path()));
    let report = check(&asked.reference, &mut caller, &mut point, run);
    println!("{}", report.lines().join("\n"));
    if let Some(out) = &more[2]
        && let Err(problem) = std::fs::write(out, format!("{:#}\n", report.json()))
    {
        eprintln!("lesscode-model: {out} cannot be written: {problem}");
        return ExitCode::from(EXIT_USAGE);
    }
    ExitCode::from(report.exit())
}
