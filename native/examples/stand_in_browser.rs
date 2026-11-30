//! A stand-in for a Chromium-based browser that prints a page to PDF, used by the tests of
//! `dashboard::pdf` and `step set-pdf` (`.kiro/specs/report-set`, tasks 7.2 and 7.3). It needs no
//! network and behaves the same on every platform.
//!
//! What it does comes from its own file name, so a test copies it under the name it needs:
//!
//! - `writes`: writes a whole PDF where `--print-to-pdf=` says, then ends with 0;
//! - `broken`: writes the start of a PDF without its end mark, then ends with 0;
//! - `nothing`: writes nothing and ends with 0;
//! - `hangs`: starts a child of its own, and both wait for ever.
//!
//! Except for `writes`, it first says on standard error that it printed no whole page.
//!
//! Beside itself it writes `seen.json` (its arguments, its working directory, and whether the
//! directory `--user-data-dir=` names was there) and, for `hangs`, `pids.txt` with both process
//! numbers.

use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode, Stdio};
use std::time::Duration;

fn forever() -> ! {
    loop {
        std::thread::sleep(Duration::from_secs(3600));
    }
}

fn value<'a>(args: &'a [String], switch: &str) -> Option<&'a str> {
    args.iter().find_map(|a| a.strip_prefix(switch))
}

fn main() -> ExitCode {
    let args: Vec<String> = std::env::args().skip(1).collect();
    if args.first().is_some_and(|a| a == "--child") {
        forever();
    }
    let me = std::env::current_exe().expect("the stand-in knows where it is");
    let beside = me.parent().unwrap_or(Path::new(".")).to_path_buf();
    let stem = me
        .file_stem()
        .unwrap_or_default()
        .to_string_lossy()
        .into_owned();
    let profile = value(&args, "--user-data-dir=").map(PathBuf::from);
    let seen = serde_json::json!({
        "args": args,
        "cwd": std::env::current_dir().map(|d| d.display().to_string()).unwrap_or_default(),
        "profile_there": profile.is_some_and(|p| p.is_dir()),
    });
    if std::fs::write(beside.join("seen.json"), seen.to_string()).is_err() {
        eprintln!("stand_in_browser: what was seen cannot be written");
        return ExitCode::from(2);
    }
    if !stem.contains("writes") {
        eprintln!("stand_in_browser: no whole page printed ({stem})");
    }
    let out = value(&args, "--print-to-pdf=").map(PathBuf::from);
    let written = match (stem.as_str(), &out) {
        (s, Some(out)) if s.contains("writes") => std::fs::write(
            out,
            b"%PDF-1.7\n1 0 obj << >> endobj\ntrailer << >>\n%%EOF\n",
        ),
        (s, Some(out)) if s.contains("broken") => std::fs::write(out, b"%PDF-1.7\n1 0 obj << >>"),
        (s, _) if s.contains("hangs") => {
            let mut child = Command::new(&me)
                .arg("--child")
                .stdin(Stdio::null())
                .spawn()
                .expect("the stand-in starts its child");
            let pids = format!("{}\n{}\n", std::process::id(), child.id());
            std::fs::write(beside.join("pids.txt"), pids).expect("the process numbers are written");
            // The child never ends, so neither does this wait.
            let _ = child.wait();
            forever();
        }
        _ => Ok(()),
    };
    match written {
        Ok(()) => ExitCode::SUCCESS,
        Err(e) => {
            eprintln!("stand_in_browser: {e}");
            ExitCode::from(2)
        }
    }
}
