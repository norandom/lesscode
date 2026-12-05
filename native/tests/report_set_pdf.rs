//! The PDF by command (`.kiro/specs/report-set`, group 7): a browser driven under a time limit,
//! with a stand-in program as the browser (example `stand_in_browser`).

mod set_support;

use lesscode_core::dashboard::pdf::{print, NotMade, NAMES};
use serde_json::Value;
use set_support::{Scratch as Inputs, STEP_FILES};
use std::ffi::OsStr;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::time::{Duration, Instant};

/// The stand-in, built beside this test binary.
fn stand_in() -> PathBuf {
    let test_binary = std::env::current_exe().unwrap();
    let profile = test_binary.parent().unwrap().parent().unwrap();
    let name = format!("stand_in_browser{}", std::env::consts::EXE_SUFFIX);
    let path = profile.join("examples").join(name);
    assert!(path.is_file(), "not run: {} was not built", path.display());
    path
}

/// A directory of its own for one test: the stand-in copied as `browser-<what>` into `browser`,
/// a page in `in`, and nothing in `out`.
struct Scratch {
    root: PathBuf,
}

impl Scratch {
    fn new(name: &str) -> Scratch {
        let root = std::env::temp_dir().join(format!("lc-pdf-{name}-{}", std::process::id()));
        let _ = fs::remove_dir_all(&root);
        for dir in ["browser", "in", "out"] {
            fs::create_dir_all(root.join(dir)).unwrap();
        }
        fs::write(root.join("in/page.html"), "<!doctype html><p>a page</p>").unwrap();
        Scratch { root }
    }

    fn browser(&self, what: &str) -> PathBuf {
        let name = format!("browser-{what}{}", std::env::consts::EXE_SUFFIX);
        let path = self.root.join("browser").join(name);
        fs::copy(stand_in(), &path).unwrap();
        path
    }

    fn page(&self) -> PathBuf {
        self.root.join("in/page.html")
    }

    fn pdf(&self) -> PathBuf {
        self.root.join("out/report.pdf")
    }

    /// The names in `out`: only what the command was asked to write may be there.
    fn left_in_out(&self) -> Vec<String> {
        let mut names: Vec<String> = fs::read_dir(self.root.join("out"))
            .unwrap()
            .map(|e| e.unwrap().file_name().to_string_lossy().into_owned())
            .collect();
        names.sort();
        names
    }

    fn seen(&self) -> Value {
        serde_json::from_slice(&fs::read(self.root.join("browser/seen.json")).unwrap()).unwrap()
    }

    /// A set of one, written by `step set` from the step file of the fixtures into `in`.
    fn set(&self) -> PathBuf {
        let inputs = Inputs::new(&format!(
            "pdf-{}",
            self.root.file_name().unwrap().to_string_lossy()
        ));
        let set = self.root.join("in/set.json");
        let (code, _, stderr) = inputs.set(&[&inputs.input(STEP_FILES[0]), &"--out", &set]);
        assert_eq!(code, Some(0), "{stderr}");
        set
    }

    /// `step set-pdf` with `args` from the scratch directory, with `env` added to its
    /// environment: exit code, standard output and error.
    fn set_pdf(
        &self,
        args: &[&dyn AsRef<OsStr>],
        env: &[(&str, &OsStr)],
    ) -> (Option<i32>, String, String) {
        let output = Command::new(env!("CARGO_BIN_EXE_lesscode-core"))
            .args(["step", "set-pdf"])
            .args(args.iter().map(|a| a.as_ref()))
            .envs(env.iter().copied())
            .current_dir(&self.root)
            .output()
            .unwrap();
        let text = |bytes: Vec<u8>| String::from_utf8(bytes).unwrap();
        (
            output.status.code(),
            text(output.stdout),
            text(output.stderr),
        )
    }
}

impl Drop for Scratch {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.root);
    }
}

/// Whether a process with this number is still running (a zombie is not).
fn running(pid: u32) -> bool {
    if cfg!(windows) {
        let out = std::process::Command::new("tasklist")
            .args(["/FI", &format!("PID eq {pid}"), "/NH", "/FO", "CSV"])
            .output()
            .unwrap();
        String::from_utf8_lossy(&out.stdout).contains(&format!("\"{pid}\""))
    } else if cfg!(target_os = "linux") {
        let stat = fs::read_to_string(format!("/proc/{pid}/stat")).unwrap_or_default();
        // The state follows the name in parentheses.
        let state = stat.rsplit(") ").next().and_then(|s| s.chars().next());
        state.is_some_and(|s| s != 'Z' && s != 'X')
    } else {
        // No /proc, as on macOS: `ps` prints the state, and nothing for a process that is gone.
        let out = std::process::Command::new("ps")
            .args(["-o", "stat=", "-p", &pid.to_string()])
            .output()
            .unwrap();
        let state = String::from_utf8_lossy(&out.stdout).trim().chars().next();
        state.is_some_and(|s| s != 'Z')
    }
}

fn not_printed(result: Result<(), NotMade>) -> String {
    match result {
        Err(NotMade::NotPrinted { why }) => why,
        other => panic!("expected no PDF, got {other:?}"),
    }
}

#[test]
fn a_pdf_that_appears_is_moved_into_place() {
    let scratch = Scratch::new("writes");
    let browser = scratch.browser("writes");
    print(&browser, &scratch.page(), &scratch.pdf(), 30).unwrap();
    assert!(fs::read(scratch.pdf()).unwrap().starts_with(b"%PDF"));
    assert_eq!(
        scratch.left_in_out(),
        ["report.pdf"],
        "no profile directory is left"
    );
    let seen = scratch.seen();
    let args: Vec<&str> = seen["args"]
        .as_array()
        .unwrap()
        .iter()
        .map(|a| a.as_str().unwrap())
        .collect();
    assert!(args.contains(&"--headless=new"), "{args:?}");
    let address = args.last().unwrap();
    assert!(
        address.starts_with("file://") && address.ends_with("page.html#print"),
        "{address}"
    );
    assert_eq!(
        seen["profile_there"], true,
        "the browser had a profile directory of its own"
    );
    let profile = args
        .iter()
        .find_map(|a| a.strip_prefix("--user-data-dir="))
        .unwrap();
    let out = fs::canonicalize(scratch.root.join("out")).unwrap();
    let work = Path::new(profile).parent().unwrap();
    assert!(!work.exists(), "the browser's directory was removed");
    let beside = fs::canonicalize(work.parent().unwrap()).unwrap();
    assert_eq!(
        beside, out,
        "the profile was beside the PDF's place: {profile}"
    );
}

#[test]
fn a_browser_that_writes_nothing_or_half_a_pdf_leaves_no_file() {
    for what in ["nothing", "broken"] {
        let scratch = Scratch::new(what);
        let browser = scratch.browser(what);
        let why = not_printed(print(&browser, &scratch.page(), &scratch.pdf(), 30));
        assert!(why.contains("without a whole PDF"), "{what}: {why}");
        let said = format!("; it said: stand_in_browser: no whole page printed (browser-{what})");
        assert!(
            why.ends_with(&said),
            "the browser's reason is passed on: {why}"
        );
        assert!(
            scratch.left_in_out().is_empty(),
            "{what}: {:?}",
            scratch.left_in_out()
        );
    }
}

#[test]
fn a_browser_that_never_ends_is_stopped_at_the_limit_with_its_child() {
    assert!(
        running(std::process::id()),
        "the look at processes sees a running one"
    );
    let scratch = Scratch::new("hangs");
    let browser = scratch.browser("hangs");
    let began = Instant::now();
    let why = not_printed(print(&browser, &scratch.page(), &scratch.pdf(), 3));
    let took = began.elapsed();
    assert!(why.contains("stopped at the time limit of 3 s"), "{why}");
    assert!(
        took >= Duration::from_secs(3) && took < Duration::from_secs(30),
        "{took:?}"
    );
    let pids = fs::read_to_string(scratch.root.join("browser/pids.txt")).unwrap();
    let pids: Vec<u32> = pids.lines().map(|l| l.parse().unwrap()).collect();
    assert_eq!(pids.len(), 2, "the stand-in and its child");
    let deadline = Instant::now() + Duration::from_secs(10);
    while pids.iter().any(|p| running(*p)) && Instant::now() < deadline {
        std::thread::sleep(Duration::from_millis(100));
    }
    for pid in &pids {
        assert!(!running(*pid), "process {pid} is left");
    }
    assert!(
        scratch.left_in_out().is_empty(),
        "{:?}",
        scratch.left_in_out()
    );
}

#[test]
fn a_browser_that_does_not_start_leaves_no_file() {
    let scratch = Scratch::new("absent");
    let browser = scratch.root.join("browser/not-there");
    let why = not_printed(print(&browser, &scratch.page(), &scratch.pdf(), 30));
    assert!(why.contains("did not start"), "{why}");
    assert!(
        scratch.left_in_out().is_empty(),
        "{:?}",
        scratch.left_in_out()
    );
}

// --- `step set-pdf` through the binary (task 7.3) ---------------------------------------------

#[test]
fn the_pdf_of_a_set_is_written_at_the_place_named_and_its_place_is_printed() {
    let scratch = Scratch::new("cmd-writes");
    let (set, browser) = (scratch.set(), scratch.browser("writes"));
    let before = fs::read(&set).unwrap();
    let (code, stdout, stderr) = scratch.set_pdf(
        &[&set, &"--out", &scratch.pdf(), &"--browser", &browser],
        &[],
    );
    assert_eq!(code, Some(0), "{stderr}");
    assert_eq!(
        stdout.trim(),
        format!("The PDF is at {}", scratch.pdf().display())
    );
    assert!(fs::read(scratch.pdf()).unwrap().starts_with(b"%PDF"));
    assert_eq!(
        scratch.left_in_out(),
        ["report.pdf"],
        "nothing else is written"
    );
    assert_eq!(fs::read(&set).unwrap(), before, "the set is as it was");
    let in_dir: Vec<_> = fs::read_dir(scratch.root.join("in")).unwrap().collect();
    assert_eq!(
        in_dir.len(),
        2,
        "the page and the set of the scratch, nothing more"
    );
    let seen = scratch.seen();
    let address = seen["args"]
        .as_array()
        .unwrap()
        .last()
        .unwrap()
        .as_str()
        .unwrap();
    assert!(
        address.ends_with("/set.html#print"),
        "the set's page was printed: {address}"
    );
}

#[test]
fn a_browser_that_makes_no_pdf_in_time_ends_with_2_and_writes_nothing() {
    for (what, seconds, says) in [
        ("nothing", "30", "without a whole PDF"),
        ("hangs", "2", "stopped at the time limit of 2 s"),
    ] {
        let scratch = Scratch::new(&format!("cmd-{what}"));
        let (set, browser) = (scratch.set(), scratch.browser(what));
        let args: [&dyn AsRef<OsStr>; 7] = [
            &set,
            &"--out",
            &scratch.pdf(),
            &"--browser",
            &browser,
            &"--seconds",
            &seconds,
        ];
        let (code, stdout, stderr) = scratch.set_pdf(&args, &[]);
        assert_eq!(code, Some(2), "{what}: {stderr}");
        assert!(
            stderr.contains("no PDF was made") && stderr.contains(says),
            "{what}: {stderr}"
        );
        assert!(stdout.is_empty(), "{what}: {stdout}");
        assert!(
            scratch.left_in_out().is_empty(),
            "{what}: {:?}",
            scratch.left_in_out()
        );
    }
}

#[test]
fn no_browser_ends_with_2_and_says_what_was_looked_for_and_where() {
    let scratch = Scratch::new("cmd-none");
    let set = scratch.set();
    let empty = scratch.root.join("browser");
    let missing = empty.join("chrome-not-there");
    let (code, _, stderr) = scratch.set_pdf(
        &[&set, &"--out", &scratch.pdf(), &"--browser", &missing],
        &[],
    );
    assert_eq!(code, Some(2), "{stderr}");
    assert!(
        stderr.contains(&format!("{} (given with --browser)", missing.display())),
        "{stderr}"
    );
    let nowhere = empty.as_os_str();
    let env = [
        ("LESSCODE_BROWSER", OsStr::new("")),
        ("PATH", nowhere),
        ("ProgramFiles", nowhere),
        // Windows sets ProgramFiles of a new process from this one, whatever the parent gave.
        ("ProgramW6432", nowhere),
        ("ProgramFiles(x86)", nowhere),
        ("LOCALAPPDATA", nowhere),
    ];
    let (code, _, stderr) = scratch.set_pdf(&[&set, &"--out", &scratch.pdf()], &env);
    assert_eq!(code, Some(2), "{stderr}");
    for name in NAMES {
        assert!(
            stderr.contains(&format!(
                "{name}{} on the search path",
                std::env::consts::EXE_SUFFIX
            )),
            "{stderr}"
        );
    }
    assert!(
        stderr.contains("--browser") && stderr.contains("LESSCODE_BROWSER"),
        "{stderr}"
    );
    assert!(
        scratch.left_in_out().is_empty(),
        "{:?}",
        scratch.left_in_out()
    );
}

#[test]
fn a_refused_set_or_a_place_in_the_way_ends_with_3_and_writes_nothing() {
    let scratch = Scratch::new("cmd-refused");
    let (set, browser) = (scratch.set(), scratch.browser("writes"));
    let newer = scratch.root.join("in/newer.json");
    let text = fs::read_to_string(&set)
        .unwrap()
        .replacen("\"schema\": 1", "\"schema\": 99", 1);
    fs::write(&newer, text).unwrap();
    let (code, _, stderr) = scratch.set_pdf(
        &[&newer, &"--out", &scratch.pdf(), &"--browser", &browser],
        &[],
    );
    assert_eq!(code, Some(3), "{stderr}");
    assert!(
        stderr.contains("newer.json") && stderr.contains("schema"),
        "{stderr}"
    );
    assert!(
        scratch.left_in_out().is_empty(),
        "{:?}",
        scratch.left_in_out()
    );
    // A file in the way stays without --force and is written over with it.
    fs::write(scratch.pdf(), "kept").unwrap();
    let args: [&dyn AsRef<OsStr>; 5] = [&set, &"--out", &scratch.pdf(), &"--browser", &browser];
    let (code, _, stderr) = scratch.set_pdf(&args, &[]);
    assert_eq!(code, Some(3), "{stderr}");
    assert!(
        stderr.contains("report.pdf") && stderr.contains("--force"),
        "{stderr}"
    );
    assert_eq!(fs::read_to_string(scratch.pdf()).unwrap(), "kept");
    let (code, _, stderr) = scratch.set_pdf(&[&args[..], &[&"--force"]].concat(), &[]);
    assert_eq!(code, Some(0), "{stderr}");
    assert!(fs::read(scratch.pdf()).unwrap().starts_with(b"%PDF"));
    // The set is never the place of the PDF, even with --force.
    let (code, _, stderr) = scratch.set_pdf(
        &[&set, &"--out", &set, &"--browser", &browser, &"--force"],
        &[],
    );
    assert_eq!(code, Some(3), "{stderr}");
    assert!(stderr.contains("is the set"), "{stderr}");
    assert!(
        fs::read_to_string(&set).unwrap().contains("\"steps\""),
        "the set is as it was"
    );
    // A time limit of no seconds is not taken.
    let (code, _, _) = scratch.set_pdf(&[&args[..], &[&"--seconds", &"0"]].concat(), &[]);
    assert_eq!(code, Some(3));
}

// --- A real browser (task 7.4) -----------------------------------------------------------------

/// The example's set of six refactorings with eight drawings (task 8.1).
const SET_SIX: &str = concat!(
    env!("CARGO_MANIFEST_DIR"),
    "/../docs/examples/report-set/set.json"
);

#[test]
fn a_real_browser_prints_the_set_of_six_where_one_is_found() {
    let browser = match lesscode_core::dashboard::pdf::find(None) {
        Ok(browser) => browser,
        Err(none) => {
            eprintln!("skipped: no real browser to print with ({none})");
            return;
        }
    };
    let scratch = Scratch::new("real");
    let began = Instant::now();
    let args: [&dyn AsRef<OsStr>; 7] = [
        &SET_SIX,
        &"--out",
        &scratch.pdf(),
        &"--browser",
        &browser,
        &"--seconds",
        &"120",
    ];
    let (code, stdout, stderr) = scratch.set_pdf(&args, &[]);
    assert_eq!(code, Some(0), "{}: {stderr}", browser.display());
    assert!(stdout.contains("The PDF is at"), "{stdout}");
    let pdf = fs::read(scratch.pdf()).unwrap();
    let tail = &pdf[pdf.len().saturating_sub(1024)..];
    assert!(pdf.starts_with(b"%PDF") && tail.windows(5).any(|w| w == b"%%EOF"));
    assert_eq!(
        scratch.left_in_out(),
        ["report.pdf"],
        "nothing else is left"
    );
    eprintln!(
        "{} printed the set of six in {:.1} s: {} bytes",
        browser.display(),
        began.elapsed().as_secs_f64(),
        pdf.len()
    );
}

/// How many processes other than the one asking have `text` in their command line.
fn processes_naming(text: &str) -> usize {
    if cfg!(windows) {
        let query = format!(
            "@(Get-CimInstance Win32_Process | Where-Object {{ $_.ProcessId -ne $PID -and $_.CommandLine -and $_.CommandLine.Contains('{}') }}).Count",
            text.replace('\'', "''")
        );
        let out = Command::new("powershell")
            .args(["-NoProfile", "-NonInteractive", "-Command", &query])
            .output()
            .unwrap();
        String::from_utf8_lossy(&out.stdout).trim().parse().unwrap()
    } else if !cfg!(target_os = "linux") {
        // No /proc, as on macOS: one line per process, its number and its command line.
        let out = Command::new("ps")
            .args(["-axo", "pid=,command="])
            .output()
            .unwrap();
        let own = std::process::id().to_string();
        let lines = String::from_utf8_lossy(&out.stdout).into_owned();
        let naming = |line: &&str| {
            let (pid, command) = line.trim_start().split_once(' ').unwrap_or((*line, ""));
            pid != own && command.contains(text) && pid.parse().is_ok_and(running)
        };
        lines.lines().filter(naming).count()
    } else {
        let all = fs::read_dir("/proc").unwrap().filter_map(|e| e.ok());
        let pids = all.filter_map(|e| e.file_name().to_str()?.parse::<u32>().ok());
        let naming = |pid: &u32| {
            let line = fs::read(format!("/proc/{pid}/cmdline")).unwrap_or_default();
            String::from_utf8_lossy(&line).contains(text) && running(*pid)
        };
        pids.filter(naming).count()
    }
}

#[test]
fn a_real_browser_on_a_page_that_never_finishes_is_stopped_and_nothing_of_it_is_left() {
    let browser = match lesscode_core::dashboard::pdf::find(None) {
        Ok(browser) => browser,
        Err(none) => {
            eprintln!("skipped: no real browser to stop ({none})");
            return;
        }
    };
    let scratch = Scratch::new("real-hang");
    let page = scratch.root.join("in/hang.html");
    let script = "<!doctype html><title>never done</title><script>while (true) {}</script>";
    fs::write(&page, script).unwrap();
    let out = scratch.root.join("out").display().to_string();
    let pdf = scratch.pdf();
    // The limit leaves room for the look at processes, which on a slow Windows machine takes
    // several seconds by itself: with a limit of 6 s the browser was stopped before it was seen.
    let printing = std::thread::spawn(move || print(&browser, &page, &pdf, 20));
    std::thread::sleep(Duration::from_secs(3));
    let while_running = processes_naming(&out);
    let why = not_printed(printing.join().unwrap());
    assert!(why.contains("stopped at the time limit of 20 s"), "{why}");
    assert!(
        while_running > 0,
        "the look at processes sees the browser while it runs"
    );
    let deadline = Instant::now() + Duration::from_secs(10);
    let mut left = processes_naming(&out);
    while left > 0 && Instant::now() < deadline {
        std::thread::sleep(Duration::from_millis(250));
        left = processes_naming(&out);
    }
    assert_eq!(
        left, 0,
        "{while_running} processes while it ran; {left} left"
    );
    assert!(
        scratch.left_in_out().is_empty(),
        "{:?}",
        scratch.left_in_out()
    );
    eprintln!("{while_running} processes of the browser while it ran, none left");
}
