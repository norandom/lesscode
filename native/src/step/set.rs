//! `step set`: one file that holds several refactorings, and the page that shows it
//! (`.kiro/specs/report-set`, tasks 6.2 to 6.4; design, "`set` and `set_pdf`").
//!
//! Every input is read and checked before anything is written. The set is written first, then the
//! page where `--page` asks for it, and each written file is printed. The command asks nothing, runs
//! none of a project's commands and writes only at the places it is given. Exit codes: 0 written;
//! 3 an input that cannot be read or is refused, a file in the way without `--force`, or a failure
//! to write. A refusal names the file and the part.

use std::fs;
use std::path::{Path, PathBuf};

use super::set_inputs::{self, Named};
use crate::dashboard::set::{self, Refused, ReportSet};
use crate::dashboard::set_build::{build, Narrow};
use crate::dashboard::set_names::{last_search, without_names, Found};
use crate::dashboard::snapshot::Tool;
use crate::dashboard::text;

#[derive(clap::Args)]
pub struct SetArgs {
    /// The inputs, in the order of the set: report pages that a run wrote with --page, and step files.
    #[arg(required = true, value_name = "INPUT")]
    pub inputs: Vec<PathBuf>,
    /// Where the set is written, as JSON.
    #[arg(long, value_name = "SET")]
    pub out: PathBuf,
    /// The notes file: notes about the set and its refactorings, labels of report pages, the author.
    #[arg(long, value_name = "NOTES")]
    pub notes: Option<PathBuf>,
    /// Also write the page with the set inside; without a place, beside the set with .html.
    #[arg(long, value_name = "PAGE", num_args = 0..=1)]
    pub page: Option<Option<PathBuf>>,
    /// Show this project by counts only: the names of its files, functions and types, its commands, repository and branch are left out of the set and the page. Repeat for several projects.
    #[arg(long = "without-names-of", value_name = "PROJECT")]
    pub without_names_of: Vec<String>,
    /// Keep only the refactorings of this project.
    #[arg(long = "only-project", value_name = "PROJECT")]
    pub only_project: Option<String>,
    /// Keep only the refactoring at this place among the inputs, counted from 1 as a note names it.
    #[arg(long = "only-step", value_name = "N")]
    pub only_step: Option<usize>,
    /// Write over a set or a page that is already there.
    #[arg(long)]
    pub force: bool,
}

/// Takes the names of each project named out of the set, then searches the texts of the set for
/// them. A distinctive name left in refuses the set; an everyday word of the page is a warning.
/// A project must be one of the inputs' (`among`); one that a narrowed set left out has nothing
/// in it, and a project named twice is taken once.
fn counted_only(
    set: &mut ReportSet,
    projects: &[String],
    among: &[String],
) -> Result<Vec<Found>, Refused> {
    let mut left = Vec::new();
    for project in projects {
        if !among.contains(project) {
            return Err(Refused::Part {
                part: "--without-names-of".to_owned(),
                why: format!("no input is about the project {project}"),
            });
        }
        let named = set.projects.iter();
        let Some(id) = named
            .into_iter()
            .find(|p| p.name.as_deref() == Some(project))
            .map(|p| p.id.clone())
        else {
            continue;
        };
        left.push((id, without_names(set, project)?));
    }
    let mut warnings = Vec::new();
    for (id, names) in &left {
        warnings.extend(last_search(set, id, names, text::own())?);
    }
    Ok(warnings)
}

fn said(place: &Path, error: impl std::fmt::Display) -> String {
    format!("{}: {error}", place.display())
}

/// One input as the reader of inputs takes it: by its file name, with its bytes.
fn named(place: &Path) -> Result<Named, String> {
    let name = place.file_name().map(|n| n.to_string_lossy().into_owned());
    let name = name.ok_or_else(|| said(place, "names no file"))?;
    let bytes = fs::read(place).map_err(|e| said(place, e))?;
    Ok(Named { name, bytes })
}

/// The places the command writes: the set, and the page where it is asked for.
fn places(args: &SetArgs) -> Result<Vec<PathBuf>, String> {
    let mut places = vec![args.out.clone()];
    if let Some(page) = &args.page {
        let page = page
            .clone()
            .unwrap_or_else(|| args.out.with_extension("html"));
        if page == args.out {
            return Err(said(
                &page,
                "the set and the page would be one file; name another",
            ));
        }
        places.push(page);
    }
    Ok(places)
}

/// The same file, where both places can be resolved.
fn same(a: &Path, b: &Path) -> bool {
    match (fs::canonicalize(a), fs::canonicalize(b)) {
        (Ok(a), Ok(b)) => a == b,
        _ => a == b,
    }
}

/// A place to write must not be an input, nor a file already there unless `--force` is given.
fn free(places: &[PathBuf], inputs: &[&PathBuf], force: bool) -> Result<(), String> {
    for place in places {
        if inputs.iter().any(|input| same(place, input)) {
            return Err(said(place, "is an input of the set; name another place"));
        }
        if place.exists() && !force {
            return Err(said(
                place,
                "is already there; give --force to write over it",
            ));
        }
    }
    Ok(())
}

/// The set from the inputs, narrowed as `narrow` says, and the projects of all inputs; nothing
/// is written here.
fn made(inputs: &[&PathBuf], narrow: &Narrow) -> Result<(ReportSet, Vec<String>), String> {
    let named = inputs
        .iter()
        .map(|place| named(place))
        .collect::<Result<Vec<_>, _>>()?;
    // A file an input names stands in that input's directory.
    let dirs: Vec<(String, PathBuf)> = inputs
        .iter()
        .zip(&named)
        .map(|(place, n)| {
            (
                n.name.clone(),
                place.parent().unwrap_or(Path::new("")).into(),
            )
        })
        .collect();
    let beside = move |input: &Named, place: &str| {
        let Some((_, dir)) = dirs.iter().find(|(name, _)| *name == input.name) else {
            return Err(format!("{} is not an input", input.name));
        };
        fs::read(dir.join(place)).map_err(|e| e.to_string())
    };
    let (entries, notes) = set_inputs::read(&named, &beside).map_err(|r| r.to_string())?;
    let tool = Tool {
        name: "lesscode-core".to_owned(),
        version: env!("CARGO_PKG_VERSION").to_owned(),
    };
    let projects = entries.iter().map(|e| e.project.clone()).collect();
    let set = build(entries, notes, narrow, tool).map_err(|r| r.to_string())?;
    Ok((set, projects))
}

pub fn run_set(args: SetArgs) -> Result<u8, String> {
    let places = places(&args)?;
    let inputs: Vec<&PathBuf> = args.inputs.iter().chain(&args.notes).collect();
    free(&places, &inputs, args.force)?;
    let narrow = Narrow {
        project: args.only_project.clone(),
        step: args.only_step,
    };
    let (mut set, projects) = made(&inputs, &narrow)?;
    let warnings =
        counted_only(&mut set, &args.without_names_of, &projects).map_err(|r| r.to_string())?;
    set::check(&set).map_err(|r| format!("the set made: {r}"))?;
    for found in warnings {
        eprintln!(
            "warning: {}: \"{}\" is a name of a project shown by counts only and a word of the page; it stays as written",
            found.place, found.word
        );
    }
    let mut texts = vec![("set", set::write(&set)?)];
    if places.len() > 1 {
        texts.push(("page", text::set(&set)?));
    }
    for (place, (what, text)) in places.iter().zip(texts) {
        fs::write(place, text).map_err(|e| said(place, e))?;
        println!("The {what} is at {}", place.display());
    }
    Ok(0)
}
