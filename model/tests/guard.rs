//! Requirement 11 (task 9.4): the endpoint guard on a scripted stub, through
//! the library. The five changes of the gate are scripted, not drawn. The
//! reference the decisions are held against is scripted too: measurements of
//! the unchanged stub whose spread of the time is wide enough for a busy test
//! machine, written with the stub's own fingerprint. `adopt` is measured on
//! the stub in the tests at the end.

mod stub_endpoint;

use lesscode_core::regenerator::Endpoint;
use lesscode_model::guard::{GuardVerdict, Observed, TrialCounts};
use lesscode_model::guard_report::GuardReport;
use lesscode_model::guard_run::{AdoptError, Caller, MAX_CALLS, Point, adopt, begin, check};
use lesscode_model::reference::{self, Reference, fingerprint};
use lesscode_model::repair::{REPAIRS, with_repairs};
use lesscode_model::taskset::{CoreCheck, Task, TaskSet, built_in};
use lesscode_model::{CallRequest, Limits, Notice, Reply, call};
use std::cell::RefCell;
use std::collections::BTreeMap;
use std::path::{Path, PathBuf};
use std::time::Duration;
use stub_endpoint::{Behaviour, Scripted, start_scripted};

struct Quiet;

impl Notice for Quiet {
    fn waiting(&self, _: &str, _: u64, _: u64, _: u32) {}
    fn still_running(&self, _: &str, _: u64) {}
    fn failed(&self, _: &str) {}
}

/// A directory that is removed when the test ends.
struct Folder(PathBuf);

impl Folder {
    fn new(name: &str) -> Self {
        let path = std::env::temp_dir().join(format!(
            "lesscode-model-guard-{name}-{}",
            std::process::id()
        ));
        let _ = std::fs::remove_dir_all(&path);
        std::fs::create_dir_all(&path).unwrap();
        Folder(path)
    }
}

impl Drop for Folder {
    fn drop(&mut self) {
        let _ = std::fs::remove_dir_all(&self.0);
    }
}

/// The unchanged stub as measured: every first reply passes and each call
/// takes `seconds`.
fn unchanged(trials: u32, seconds: f64) -> Observed {
    Observed {
        trials,
        not_run: 0,
        first_passed: trials,
        passed: trials,
        calls: trials,
        answered: trials,
        cut_off: 0,
        call_seconds: vec![seconds; trials as usize],
        reported: vec!["stub-model-1".to_owned()],
    }
}

/// At each size one measurement's calls took five times as long as the
/// others': the time tolerance is 4.1, so a call of up to a quarter of a
/// second is as at the reference and one of 0.4 s is not.
fn scripted_reference(set: &TaskSet, endpoint: &Endpoint, path: &Path) {
    let with_one_slow = |trials: u32, count: usize| {
        let mut all = vec![unchanged(trials, 0.05); count - 1];
        all.push(unchanged(trials, 0.25));
        all
    };
    let spread = BTreeMap::from([
        (5, with_one_slow(5, 20)),
        (20, with_one_slow(20, 11)),
        (40, with_one_slow(40, 10)),
    ]);
    let reference = Reference::new("built-in", fingerprint(set, REPAIRS, endpoint), spread);
    reference::write(path, &reference).unwrap();
}

struct Setup {
    stub: Scripted,
    endpoint: Endpoint,
    set: TaskSet,
    core: CoreCheck,
    folder: Folder,
    reference: PathBuf,
}

fn setup(name: &str) -> Setup {
    let stub = start_scripted();
    let endpoint = Endpoint::new(
        "openai",
        &format!("{}/v1", stub.stub.address),
        "stub-model",
        "test-key-of-the-guard",
    );
    let (set, core) = built_in().unwrap();
    let folder = Folder::new(name);
    let reference = folder.0.join("built-in.json");
    scripted_reference(&set, &endpoint, &reference);
    Setup {
        stub,
        endpoint,
        set,
        core,
        folder,
        reference,
    }
}

/// The run's own work as an integration point does it: each trial one
/// `with_repairs` on a task of the point's set, counted, its calls recorded.
fn run_work(endpoint: &Endpoint, point: &mut Point, trials: u32, record: &Path) -> TrialCounts {
    let (set, mut counts) = (point.set, TrialCounts::default());
    for trial in 0..trials {
        let task = &set.tasks[trial as usize % set.tasks.len()];
        let outcome = with_repairs(
            &mut |request: &CallRequest| {
                call(endpoint, request, &Limits::default(), &Quiet, Some(record))
            },
            &task.request,
            &mut |reply: &Reply| (point.check)(task, &reply.text),
            point.repairs,
        );
        counts.add(&outcome);
    }
    counts
}

/// `begin` on the unchanged stub; `during` for the run of `trials` trials
/// (no run when 0); `after` from then on; `end`.
fn guarded(
    setup: &mut Setup,
    during: Behaviour,
    trials: u32,
    after: Option<Behaviour>,
) -> GuardReport {
    let told = |_: &str| {};
    let mut caller = Caller::new(&setup.endpoint, &Quiet, &told);
    let core = &mut setup.core;
    let mut judge = |task: &Task, text: &str| core.judge(task, text);
    let mut point = Point {
        name: "built-in",
        set: &setup.set,
        check: &mut judge,
        repairs: REPAIRS,
    };
    let guard = begin(&setup.reference, &mut caller, &mut point);
    setup.stub.set(during);
    let record = setup.folder.0.join("run.jsonl");
    let counts = (trials > 0).then(|| run_work(&setup.endpoint, &mut point, trials, &record));
    if let Some(after) = after {
        setup.stub.set(after);
    }
    guard.end(
        &mut caller,
        &mut point,
        counts.as_ref().map(|c| (c, record.as_path())),
    )
}

fn moved(report: &GuardReport) -> Vec<&str> {
    report.moved.iter().map(|m| m.measure.as_str()).collect()
}

/// One change of the gate, made before the run: the verdict says the
/// endpoint lowered the process and names `expected`; the run's counts are
/// returned and its results marked.
fn lowered(name: &str, change: Behaviour, expected: &str) -> (GuardReport, usize) {
    let mut setup = setup(name);
    let report = guarded(&mut setup, change, 5, None);
    let lines = report.lines().join("\n");
    assert_eq!(report.verdict, GuardVerdict::Lowered, "{lines}");
    assert!(moved(&report).contains(&expected), "{lines}");
    assert_eq!(
        report.run.as_ref().map(|run| run.trials),
        Some(5),
        "{lines}"
    );
    assert!(report.marks_results);
    assert_eq!(report.exit(), 5);
    assert!(lines.contains("marked not valid and not stable"), "{lines}");
    (report, setup.stub.requests())
}

#[test]
fn replies_cut_off_lower_the_process() {
    let cut_off = Behaviour {
        output_limit: Some(30),
        ..Behaviour::default()
    };
    lowered("cut-off", cut_off, "share of answered calls cut off");
}

#[test]
fn refused_requests_lower_the_process() {
    let refused = Behaviour {
        refused: (3, 10),
        ..Behaviour::default()
    };
    lowered("refused", refused, "share of trials not run");
}

#[test]
fn a_weaker_model_lowers_the_process() {
    let weaker = Behaviour {
        first_wrong: (1, 2),
        ..Behaviour::default()
    };
    lowered("weaker", weaker, "first-reply share");
}

#[test]
fn a_slower_endpoint_lowers_the_process() {
    let slow = Behaviour {
        hold: Duration::from_millis(400),
        ..Behaviour::default()
    };
    let (report, _) = lowered("slow", slow, "median seconds per answered call");
    assert!(
        report.full.is_some(),
        "the counts moved, so a full measurement was made"
    );
}

#[test]
fn another_reported_model_lowers_the_process_without_a_full_measurement() {
    let renamed = Behaviour {
        names: vec!["stub-model-2".to_owned()],
        ..Behaviour::default()
    };
    let (report, requests) = lowered("renamed", renamed, "reported model name");
    assert_eq!(report.moved.len(), 1);
    assert_eq!(report.moved[0].now, "stub-model-2");
    assert_eq!(report.moved[0].reference, "stub-model-1");
    assert!(report.full.is_none());
    assert_eq!(requests, 15, "five before, five of the run, five after");
}

#[test]
fn the_unchanged_stub_is_as_at_the_reference_without_a_full_measurement() {
    let mut setup = setup("unchanged");
    let report = guarded(&mut setup, Behaviour::default(), 5, None);
    let lines = report.lines().join("\n");
    assert_eq!(report.verdict, GuardVerdict::AsAtReference, "{lines}");
    assert!(report.moved.is_empty() && !report.marks_results);
    assert_eq!(report.exit(), 0);
    assert!(report.full.is_none());
    assert_eq!(report.run.as_ref().map(|run| run.trials), Some(5));
    assert_eq!(
        setup.stub.requests(),
        15,
        "no request of a full measurement"
    );
    assert!(
        lines.starts_with("verdict: endpoint as at the reference"),
        "{lines}"
    );
    assert!(
        lines.contains("first-reply share: 1.0000 (reference 1.0000"),
        "{lines}"
    );

    // `check`, for a run already made or none: one short check.
    let before = setup.stub.requests();
    let told = |_: &str| {};
    let mut caller = Caller::new(&setup.endpoint, &Quiet, &told);
    let core = &mut setup.core;
    let mut judge = |task: &Task, text: &str| core.judge(task, text);
    let mut point = Point {
        name: "built-in",
        set: &setup.set,
        check: &mut judge,
        repairs: REPAIRS,
    };
    let report = check(&setup.reference, &mut caller, &mut point, None);
    assert_eq!(report.verdict, GuardVerdict::AsAtReference);
    assert_eq!(
        (report.before.is_none(), report.after.is_some()),
        (true, true)
    );
    assert_eq!(setup.stub.requests() - before, 5);
    assert_eq!(report.json()["verdict"], "endpoint as at the reference");
}

#[test]
fn an_endpoint_that_changes_during_the_run_is_caught_by_the_check_after_it() {
    let mut setup = setup("during");
    let weaker = Behaviour {
        first_wrong: (1, 2),
        ..Behaviour::default()
    };
    let report = guarded(&mut setup, weaker, 0, None);
    let lines = report.lines().join("\n");
    assert_eq!(report.verdict, GuardVerdict::Lowered, "{lines}");
    assert!(moved(&report).contains(&"first-reply share"), "{lines}");
    assert_eq!(report.before.as_ref().unwrap().first_passed, 5, "{lines}");
    assert!(report.after.as_ref().unwrap().first_passed < 5, "{lines}");
    assert!(report.full.is_some() && report.marks_results);
}

#[test]
fn one_failed_trial_in_40_is_no_breach() {
    let mut setup = setup("one-in-40");
    let one_refused = Behaviour {
        refused: (1, 1_000),
        ..Behaviour::default()
    };
    let report = guarded(&mut setup, one_refused, 40, Some(Behaviour::default()));
    let lines = report.lines().join("\n");
    assert_eq!(report.verdict, GuardVerdict::AsAtReference, "{lines}");
    let run = report.run.as_ref().unwrap();
    assert_eq!((run.trials, run.not_run), (40, 1));
    assert!(
        lines.contains("held against the tolerances for 40"),
        "{lines}"
    );
    assert!(report.full.is_none() && !report.marks_results);
    assert_eq!(setup.stub.requests(), 50);
}

#[test]
fn a_changed_task_set_and_a_missing_file_give_no_valid_reference() {
    let mut setup = setup("no-valid");
    let mut changed = setup.set.clone();
    changed.tasks[0]
        .request
        .user
        .push_str("\nOne more sentence.");
    let told = |_: &str| {};
    let mut caller = Caller::new(&setup.endpoint, &Quiet, &told);
    let core = &mut setup.core;
    let mut judge = |task: &Task, text: &str| core.judge(task, text);
    let mut point = Point {
        name: "built-in",
        set: &changed,
        check: &mut judge,
        repairs: REPAIRS,
    };
    let guard = begin(&setup.reference, &mut caller, &mut point);
    let record = setup.folder.0.join("run.jsonl");
    let counts = run_work(&setup.endpoint, &mut point, 4, &record);
    let report = guard.end(&mut caller, &mut point, Some((&counts, &record)));
    let GuardVerdict::NoValidReference { why } = &report.verdict else {
        panic!("{:?}", report.verdict);
    };
    assert_eq!(why, "the task set changed");
    assert_eq!(report.run.as_ref().map(|run| run.trials), Some(4));
    assert!(report.marks_results);
    assert_eq!(report.exit(), 5);
    assert!((report.before.is_none() && report.after.is_none() && report.full.is_none()));
    assert_eq!(setup.stub.requests(), 4, "the run's calls only");
    assert_eq!(report.json()["why"], "the task set changed");

    let missing = setup.folder.0.join("no-such-reference.json");
    let mut point = Point {
        name: "built-in",
        set: &setup.set,
        check: &mut judge,
        repairs: REPAIRS,
    };
    let report = check(&missing, &mut caller, &mut point, Some((&counts, &record)));
    let GuardVerdict::NoValidReference { why } = &report.verdict else {
        panic!("{:?}", report.verdict);
    };
    assert!(why.contains("there is no reference file"), "{why}");
    assert!(report.run.is_some() && report.marks_results);
}

/// `adopt` on the stub with `behaviour`, at most `max_calls` calls; the
/// lines it told and what the stub saw.
fn adopted(
    name: &str,
    behaviour: Behaviour,
    max_calls: u32,
) -> (Result<Reference, AdoptError>, Vec<String>, Setup) {
    let mut setup = setup(name);
    setup.stub.set(behaviour);
    let told = RefCell::new(Vec::new());
    let tell = |line: &str| told.borrow_mut().push(line.to_owned());
    let mut caller = Caller::new(&setup.endpoint, &Quiet, &tell);
    let core = &mut setup.core;
    let mut judge = |task: &Task, text: &str| core.judge(task, text);
    let mut point = Point {
        name: "built-in",
        set: &setup.set,
        check: &mut judge,
        repairs: REPAIRS,
    };
    let records = setup.folder.0.join("records");
    let outcome = adopt(&mut caller, &mut point, &records, max_calls);
    assert_eq!(caller.calls() as usize, setup.stub.requests());
    (outcome, told.into_inner(), setup)
}

#[test]
fn adopting_measures_the_spread_one_call_at_a_time_and_gives_a_reference_begin_accepts() {
    let (outcome, told, mut setup) = adopted("adopt", Behaviour::default(), MAX_CALLS);
    let adopted = outcome.unwrap();
    let sizes: Vec<(u32, usize)> = adopted
        .spread
        .iter()
        .map(|(size, all)| (*size, all.len()))
        .collect();
    assert_eq!(sizes, [(5, 20), (20, 11), (40, 10)]);
    assert_eq!(adopted.reference.trials, 220);
    assert_eq!(adopted.reference.reported, ["stub-model-1"]);
    assert_eq!(setup.stub.requests(), 720, "every first reply passed");
    assert_eq!(setup.stub.stub.most_open(), 1, "one call at a time");
    assert_eq!(told.len(), 42, "{told:?}");
    assert!(
        told[0].contains("41 measurements, 720 trials"),
        "{}",
        told[0]
    );
    let records = std::fs::read_dir(setup.folder.0.join("records"))
        .unwrap()
        .count();
    assert_eq!(records, 41, "a record of its own for each measurement");

    reference::write(&setup.reference, &adopted).unwrap();
    let report = guarded(&mut setup, Behaviour::default(), 0, None);
    assert!(
        !matches!(report.verdict, GuardVerdict::NoValidReference { .. }),
        "{:?}",
        report.verdict
    );
    assert_eq!(report.reference.as_ref(), Some(&adopted));
}

#[test]
fn adopting_stops_at_the_call_limit() {
    let (outcome, _, setup) = adopted("limit", Behaviour::default(), 30);
    assert_eq!(
        outcome.unwrap_err(),
        AdoptError::CallLimit {
            limit: 30,
            measurement: 2
        }
    );
    assert_eq!(setup.stub.requests(), 30, "no call past the limit");
}

#[test]
fn no_reference_when_a_measurement_had_more_than_a_fifth_of_its_trials_not_run() {
    let refused = Behaviour {
        refused: (1, 2),
        ..Behaviour::default()
    };
    let (outcome, _, _) = adopted("not-run", refused, MAX_CALLS);
    let error = outcome.unwrap_err();
    assert!(
        matches!(
            error,
            AdoptError::NotRun {
                measurement: 1,
                trials: 20,
                ..
            }
        ),
        "{error:?}"
    );
    assert!(error.to_string().contains("more than a fifth"), "{error}");
}

#[test]
fn no_reference_when_two_model_names_were_reported() {
    let two = Behaviour {
        names: vec!["stub-model-1".to_owned(), "stub-model-2".to_owned()],
        ..Behaviour::default()
    };
    let (outcome, _, _) = adopted("two-names", two, MAX_CALLS);
    assert_eq!(
        outcome.unwrap_err(),
        AdoptError::Names {
            measurement: 1,
            names: vec!["stub-model-1".to_owned(), "stub-model-2".to_owned()]
        }
    );
}
