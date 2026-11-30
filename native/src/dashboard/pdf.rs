//! The PDF of a page, printed by a browser that is already on the machine (`.kiro/specs/report-set`,
//! tasks 7.1 and 7.2; design, "`dashboard::pdf`").
//!
//! `find` looks for a Chromium-based browser in a fixed order; nothing is downloaded or installed.

use std::ffi::OsString;
use std::fmt;
use std::path::{Path, PathBuf};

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

#[cfg(test)]
mod tests {
    use super::*;
    use std::fs;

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
