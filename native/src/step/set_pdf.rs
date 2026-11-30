//! `step set-pdf`: the PDF of a set, printed by a browser that is already on the machine
//! (`.kiro/specs/report-set`, task 7.3; design, "`set` and `set_pdf`").
//!
//! The set is read and checked first. Its page is written into a directory of its own beside the
//! PDF's place, printed there, and the directory is removed. The command asks nothing and writes
//! only at the place it is given. Exit codes: 0 written; 3 a set that cannot be read or is refused,
//! a file in the way without `--force`, or a place that is the set; 2 no browser found, or no PDF
//! made in time, with no file written.

use std::fs;
use std::path::{Path, PathBuf};

use crate::dashboard::pdf::{self, NotMade};
use crate::dashboard::{set, text};

#[derive(clap::Args)]
pub struct SetPdfArgs {
    /// The set, as `step set` wrote it.
    #[arg(value_name = "SET")]
    pub set: PathBuf,
    /// Where the PDF is written.
    #[arg(long, value_name = "PDF")]
    pub out: PathBuf,
    /// The browser to print with: Chrome, Chromium or Edge. Without it: the one LESSCODE_BROWSER names, then chrome, google-chrome, chromium, chromium-browser, msedge and microsoft-edge on the search path, then on Windows their usual places.
    #[arg(long, value_name = "BROWSER")]
    pub browser: Option<PathBuf>,
    /// How long the browser may take, in seconds; then it and whatever it started are stopped.
    #[arg(long, value_name = "N", default_value_t = 60, value_parser = clap::value_parser!(u64).range(1..))]
    pub seconds: u64,
    /// Write over a PDF that is already there.
    #[arg(long)]
    pub force: bool,
}

fn said(place: &Path, error: impl std::fmt::Display) -> String {
    format!("{}: {error}", place.display())
}

/// The place for the PDF must not be the set, nor a file already there unless `--force` is given.
fn free(args: &SetPdfArgs) -> Result<(), String> {
    let same = match (fs::canonicalize(&args.out), fs::canonicalize(&args.set)) {
        (Ok(out), Ok(set)) => out == set,
        _ => args.out == args.set,
    };
    if same {
        return Err(said(
            &args.out,
            "is the set; name another place for the PDF",
        ));
    }
    if args.out.exists() && !args.force {
        return Err(said(
            &args.out,
            "is already there; give --force to write over it",
        ));
    }
    Ok(())
}

/// The page of the set in a directory of its own beside the PDF's place, printed there; the
/// directory is removed whatever the browser did.
fn printed(browser: &Path, page: &str, args: &SetPdfArgs) -> Result<(), NotMade> {
    let place = std::path::absolute(&args.out).unwrap_or_else(|_| args.out.clone());
    let name = place.file_name().unwrap_or_default().to_string_lossy();
    let dir = place.parent().unwrap_or(Path::new("."));
    let dir = dir.join(format!(".{name}.page-{}", std::process::id()));
    let file = dir.join("set.html");
    let written = fs::create_dir_all(&dir).and_then(|()| fs::write(&file, page));
    let result = match written {
        Ok(()) => pdf::print(browser, &file, &args.out, args.seconds),
        Err(e) => Err(NotMade::NotPrinted {
            why: said(&file, e),
        }),
    };
    let _ = fs::remove_dir_all(&dir);
    result
}

pub fn run_set_pdf(args: SetPdfArgs) -> Result<u8, String> {
    free(&args)?;
    let read = fs::read_to_string(&args.set).map_err(|e| said(&args.set, e))?;
    let report_set = set::read(&read).map_err(|refused| said(&args.set, refused))?;
    let page = text::set(&report_set)?;
    let made =
        pdf::find(args.browser.as_deref()).and_then(|browser| printed(&browser, &page, &args));
    match made {
        Ok(()) => {
            println!("The PDF is at {}", args.out.display());
            Ok(0)
        }
        Err(not_made) => {
            eprintln!("{not_made}");
            Ok(2)
        }
    }
}
