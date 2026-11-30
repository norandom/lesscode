//! The PDF of a page, printed by a browser that is already on the machine (`.kiro/specs/report-set`,
//! tasks 7.1 and 7.2; design, "`dashboard::pdf`").
//!
//! `find` looks for a Chromium-based browser in a fixed order; nothing is downloaded or installed.
//! `print` starts it without a window, with a profile directory of its own, on the page's address
//! with the print mark, under a time limit. At the limit the command runner of core stops the
//! browser and whatever it started. What the browser writes stays in one directory beside the PDF's
//! place, which is removed in every case; the PDF is moved into place only when it is whole.

use std::collections::BTreeMap;
use std::ffi::OsString;
use std::fmt;
use std::fs;
use std::path::{Path, PathBuf};
use std::time::Duration;

use crate::adapters::driver::process;

/// The variable that names a browser when `--browser` is not given.
pub const VARIABLE: &str = "LESSCODE_BROWSER";

/// The browsers looked for on the search path, in this order.
pub const NAMES: [&str; 6] = [
    "chrome",
    "google-chrome",
    "chromium",
    "chromium-browser",
    "msedge",
    "microsoft-edge",
];

/// On Windows, the program directories and the usual places of the browsers below them.
const ROOTS: [&str; 3] = ["ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"];
const TAILS: [&str; 3] = [
    r"Google\Chrome\Application\chrome.exe",
    r"Chromium\Application\chrome.exe",
    r"Microsoft\Edge\Application\msedge.exe",
];

/// What the browser is told besides where to print: no window, no first-run questions, no
/// extensions, no fetching in the background, no header or footer on the sheets.
const SWITCHES: [&str; 8] = [
    "--headless=new",
    "--disable-gpu",
    "--no-first-run",
    "--no-default-browser-check",
    "--disable-extensions",
    "--disable-background-networking",
    "--disable-component-update",
    "--no-pdf-header-footer",
];

/// Why no PDF was made.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum NotMade {
    /// No browser was found; what was looked for, and where.
    NoBrowser { looked_for: Vec<String> },
    /// The browser ended without a whole PDF, or was stopped at the time limit.
    NotPrinted { why: String },
}

impl fmt::Display for NotMade {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            NotMade::NoBrowser { looked_for } => write!(
                f,
                "no browser found; looked for {}. Name a Chrome, Chromium or Edge with --browser or {VARIABLE}",
                looked_for.join("; ")
            ),
            NotMade::NotPrinted { why } => write!(f, "no PDF was made: {why}"),
        }
    }
}

/// The browser to print with: the path given (`named`), else the one `LESSCODE_BROWSER` names,
/// else the first of `NAMES` on the search path, else on Windows the first of the usual places.
/// A path that is given or named is the only one tried.
pub fn find(named: Option<&Path>) -> Result<PathBuf, NotMade> {
    find_in(named, &|key| std::env::var_os(key), cfg!(windows))
}

fn find_in(
    named: Option<&Path>,
    env: &dyn Fn(&str) -> Option<OsString>,
    windows: bool,
) -> Result<PathBuf, NotMade> {
    let only = |path: PathBuf, how: String| match path.is_file() {
        true => Ok(path),
        false => Err(NotMade::NoBrowser {
            looked_for: vec![format!("{} ({how})", path.display())],
        }),
    };
    if let Some(path) = named {
        return only(path.to_path_buf(), "given with --browser".to_owned());
    }
    if let Some(path) = env(VARIABLE).filter(|value| !value.is_empty()) {
        return only(PathBuf::from(path), format!("named by {VARIABLE}"));
    }
    let dirs: Vec<PathBuf> = env("PATH")
        .map(|value| std::env::split_paths(&value).collect())
        .unwrap_or_default();
    let suffix = if windows { ".exe" } else { "" };
    let mut looked_for = Vec::new();
    for name in NAMES {
        let file = format!("{name}{suffix}");
        if let Some(found) = dirs.iter().map(|d| d.join(&file)).find(|p| p.is_file()) {
            return Ok(found);
        }
        looked_for.push(format!("{file} on the search path"));
    }
    for root in ROOTS.iter().filter(|_| windows).filter_map(|r| env(r)) {
        for tail in TAILS {
            let place = Path::new(&root).join(tail);
            if place.is_file() {
                return Ok(place);
            }
            looked_for.push(place.display().to_string());
        }
    }
    Err(NotMade::NoBrowser { looked_for })
}

fn not_printed(why: String) -> NotMade {
    NotMade::NotPrinted { why }
}

/// The address of a page file, with the mark that makes the page lay itself out for print.
fn address(page: &Path) -> String {
    let mut path = page.as_os_str().as_encoded_bytes().to_vec();
    if cfg!(windows) {
        path.iter_mut()
            .filter(|b| **b == b'\\')
            .for_each(|b| *b = b'/');
    }
    // A verbatim path of Windows: `//?/UNC/host/share/...` or `//?/D:/...`.
    let (head, path) = match path.strip_prefix(b"//?/UNC/") {
        Some(rest) => ("file://", rest.to_vec()),
        None => match path.strip_prefix(b"//?/") {
            Some(rest) => ("file:///", rest.to_vec()),
            None if path.starts_with(b"/") => ("file://", path),
            None => ("file:///", path),
        },
    };
    let mut text = head.to_owned();
    for byte in path {
        match byte.is_ascii_alphanumeric() || b"-._~/:".contains(&byte) {
            true => text.push(byte as char),
            false => text.push_str(&format!("%{byte:02X}")),
        }
    }
    text + "#print"
}

/// A PDF that begins as one and has its end mark near its end.
fn whole(bytes: &[u8]) -> bool {
    let tail = &bytes[bytes.len().saturating_sub(1024)..];
    bytes.starts_with(b"%PDF") && tail.windows(5).any(|w| w == b"%%EOF")
}

/// The directory beside the PDF's place where the browser keeps its profile and its print.
fn work_of(pdf: &Path) -> Result<PathBuf, NotMade> {
    let shown = pdf.display();
    let name = pdf
        .file_name()
        .ok_or_else(|| not_printed(format!("{shown} names no file")))?;
    let place = std::path::absolute(pdf).map_err(|e| not_printed(format!("{shown}: {e}")))?;
    let dir = place.parent().unwrap_or(Path::new("."));
    let name = format!(".{}.print-{}", name.to_string_lossy(), std::process::id());
    Ok(dir.join(name))
}

/// Removes the directory; a browser that just ended may hold its profile for a moment.
fn remove(work: &Path) -> Result<(), String> {
    let mut last = String::new();
    for _ in 0..100 {
        match fs::remove_dir_all(work) {
            Ok(()) => return Ok(()),
            Err(_) if !work.exists() => return Ok(()),
            Err(e) => last = e.to_string(),
        }
        std::thread::sleep(Duration::from_millis(100));
    }
    Err(format!("{} could not be removed: {last}", work.display()))
}

/// The browser's last line of output, as the reason it gives, cut to a line's length.
fn last_said(output: &str) -> String {
    match output.lines().map(str::trim).rfind(|line| !line.is_empty()) {
        Some(line) => format!("; it said: {}", line.chars().take(300).collect::<String>()),
        None => String::new(),
    }
}

/// The browser's command: no window, its own profile, the print into `part`, the page's address.
fn command(program: &str, profile: &Path, part: &Path, page: &Path) -> Vec<String> {
    let mut command = vec![program.to_owned()];
    command.extend(SWITCHES.map(str::to_owned));
    command.push(format!("--user-data-dir={}", profile.display()));
    command.push(format!("--print-to-pdf={}", part.display()));
    command.push(address(page));
    command
}

/// Prints `page` to `pdf` with `browser`, waiting at most `seconds`. A file at `pdf` is written
/// over; the caller decides whether one may be. In every case the browser's directory is removed,
/// and nothing is at `pdf` unless the PDF was whole.
pub fn print(browser: &Path, page: &Path, pdf: &Path, seconds: u64) -> Result<(), NotMade> {
    let shown = browser.display();
    let program = browser
        .to_str()
        .ok_or_else(|| not_printed(format!("{shown} is not a path in Unicode")))?;
    let page =
        fs::canonicalize(page).map_err(|e| not_printed(format!("{}: {e}", page.display())))?;
    let work = work_of(pdf)?;
    let (profile, part) = (work.join("profile"), work.join("print.pdf"));
    let _ = fs::remove_dir_all(&work);
    fs::create_dir_all(&profile).map_err(|e| not_printed(format!("{}: {e}", profile.display())))?;
    let command = command(program, &profile, &part, &page);
    let limit = Duration::from_secs(seconds);
    let done = process::run(&command, &work, &BTreeMap::new(), limit);
    let printed = match (&done.launch_error, done.timed_out) {
        (Some(why), _) => Err(format!("{shown} did not start: {why}")),
        (None, true) => Err(format!(
            "{shown} was stopped at the time limit of {seconds} s"
        )),
        (None, false) if !fs::read(&part).is_ok_and(|b| whole(&b)) => Err(format!(
            "{shown} ended after {:.1} s without a whole PDF{}",
            done.seconds,
            last_said(&done.output)
        )),
        (None, false) => fs::rename(&part, pdf).map_err(|e| format!("{}: {e}", pdf.display())),
    };
    match (printed, remove(&work)) {
        (Ok(()), Ok(())) => Ok(()),
        (Ok(()), Err(left)) => {
            let _ = fs::remove_file(pdf);
            Err(not_printed(left))
        }
        (Err(why), _) => Err(not_printed(why)),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_address_is_a_file_address_with_the_print_mark() {
        if cfg!(windows) {
            let page = Path::new(r"\\?\D:\a b\set#1.html");
            assert_eq!(address(page), "file:///D:/a%20b/set%231.html#print");
            let page = Path::new(r"\\?\UNC\host\share\p.html");
            assert_eq!(address(page), "file://host/share/p.html#print");
        } else {
            let page = Path::new("/tmp/a b/set#1.html");
            assert_eq!(address(page), "file:///tmp/a%20b/set%231.html#print");
        }
    }

    #[test]
    fn a_pdf_is_whole_with_its_head_and_its_end_mark() {
        assert!(whole(b"%PDF-1.4\n...\n%%EOF\n"));
        assert!(!whole(b"%PDF-1.4\n... cut"));
        assert!(!whole(b"<html>%%EOF"));
        assert!(!whole(b""));
    }

    /// A directory of its own for one test, with empty files as the browsers.
    fn scratch(name: &str) -> PathBuf {
        let dir = std::env::temp_dir().join(format!("lc-pdf-{name}-{}", std::process::id()));
        let _ = fs::remove_dir_all(&dir);
        fs::create_dir_all(&dir).unwrap();
        dir
    }

    fn stand_in(path: &Path) -> PathBuf {
        fs::create_dir_all(path.parent().unwrap()).unwrap();
        fs::write(path, b"").unwrap();
        path.to_path_buf()
    }

    fn env_of(pairs: Vec<(&'static str, OsString)>) -> impl Fn(&str) -> Option<OsString> {
        move |key| {
            pairs
                .iter()
                .find(|(k, _)| *k == key)
                .map(|(_, v)| v.clone())
        }
    }

    fn search_path(dirs: &[&Path]) -> OsString {
        std::env::join_paths(dirs).unwrap()
    }

    #[test]
    fn the_path_given_comes_before_the_variable_and_the_variable_before_the_search_path() {
        let dir = scratch("order");
        let given = stand_in(&dir.join("given/browser"));
        let variable = stand_in(&dir.join("variable/browser"));
        stand_in(&dir.join("bin/chrome"));
        let env = env_of(vec![
            (VARIABLE, variable.clone().into()),
            ("PATH", search_path(&[&dir.join("bin")])),
        ]);
        assert_eq!(find_in(Some(&given), &env, false), Ok(given));
        assert_eq!(find_in(None, &env, false), Ok(variable));
        let env = env_of(vec![
            (VARIABLE, "".into()),
            ("PATH", search_path(&[&dir.join("bin")])),
        ]);
        assert_eq!(
            find_in(None, &env, false),
            Ok(dir.join("bin/chrome")),
            "an empty variable names nothing"
        );
        let _ = fs::remove_dir_all(&dir);
    }

    #[test]
    fn on_the_search_path_the_order_of_the_names_comes_before_the_order_of_the_directories() {
        let dir = scratch("names");
        stand_in(&dir.join("one/msedge"));
        let chromium = stand_in(&dir.join("two/chromium"));
        let env = env_of(vec![(
            "PATH",
            search_path(&[&dir.join("one"), &dir.join("two")]),
        )]);
        assert_eq!(find_in(None, &env, false), Ok(chromium));
        let _ = fs::remove_dir_all(&dir);
    }

    #[test]
    fn on_windows_the_search_path_comes_before_the_usual_places() {
        let dir = scratch("places");
        let root = dir.join("programs");
        let edge = stand_in(&root.join(TAILS[2]));
        let env = env_of(vec![
            ("ProgramFiles", root.clone().into()),
            ("PATH", "".into()),
        ]);
        assert_eq!(find_in(None, &env, true), Ok(edge));
        let on_path = stand_in(&dir.join("bin/microsoft-edge.exe"));
        let env = env_of(vec![
            ("ProgramFiles", root.into()),
            ("PATH", search_path(&[&dir.join("bin")])),
        ]);
        assert_eq!(find_in(None, &env, true), Ok(on_path));
        let _ = fs::remove_dir_all(&dir);
    }

    #[test]
    fn when_none_is_there_the_answer_lists_what_was_looked_for_and_where() {
        let dir = scratch("none");
        let env = env_of(vec![
            ("PATH", search_path(&[&dir])),
            ("LOCALAPPDATA", dir.join("local").into()),
        ]);
        let Err(NotMade::NoBrowser { looked_for }) = find_in(None, &env, true) else {
            panic!("nothing is there")
        };
        let names: Vec<String> = NAMES
            .iter()
            .map(|n| format!("{n}.exe on the search path"))
            .collect();
        assert_eq!(looked_for[..6], names[..]);
        let places: Vec<String> = TAILS
            .iter()
            .map(|t| dir.join("local").join(t).display().to_string())
            .collect();
        assert_eq!(looked_for[6..], places[..]);
        let said = NotMade::NoBrowser { looked_for }.to_string();
        assert!(
            said.contains("chromium-browser.exe on the search path") && said.contains(VARIABLE),
            "{said}"
        );
        // A path given or named that is not there is the only one tried.
        let missing = dir.join("nowhere/chrome.exe");
        let Err(NotMade::NoBrowser { looked_for }) = find_in(Some(&missing), &env, true) else {
            panic!("the path given is not there")
        };
        assert_eq!(
            looked_for,
            [format!("{} (given with --browser)", missing.display())]
        );
        let env = env_of(vec![(VARIABLE, missing.clone().into())]);
        let Err(NotMade::NoBrowser { looked_for }) = find_in(None, &env, false) else {
            panic!("the path named is not there")
        };
        assert_eq!(
            looked_for,
            [format!("{} (named by {VARIABLE})", missing.display())]
        );
        let _ = fs::remove_dir_all(&dir);
    }
}
