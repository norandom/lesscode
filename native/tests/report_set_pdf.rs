//! The PDF by command (`.kiro/specs/report-set`, group 7): a browser driven under a time limit,
//! with a stand-in program as the browser (example `stand_in_browser`).

use lesscode_core::dashboard::pdf::{print, NotMade};
use serde_json::Value;
use std::fs;
use std::path::{Path, PathBuf};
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
    } else {
        let stat = fs::read_to_string(format!("/proc/{pid}/stat")).unwrap_or_default();
        // The state follows the name in parentheses.
        let state = stat.rsplit(") ").next().and_then(|s| s.chars().next());
        state.is_some_and(|s| s != 'Z' && s != 'X')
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
