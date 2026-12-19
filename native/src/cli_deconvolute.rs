//! Deconvolution CLI subcommands for static analysis, mutation, and density gating.
//!
//! Governed by:
//! - REQ-DOG-2.1 through REQ-DOG-2.5, REQ-DOG-6.1 through REQ-DOG-6.3
//! - `.kiro/specs/dogfood-self-application/design.md`

use crate::scope::discovery::inventory::selection::Review;
use clap::Subcommand;
use serde::Serialize;
use std::fs;
use std::path::{Path, PathBuf};

use crate::adapters::capabilities::normalize_lang;
use crate::adapters::driver::cli::{self as driver_cli, emit_json};
use crate::adapters::driver::measure::{measure, Size};
use crate::adapters::driver::registry::embedded;
use crate::adapters::driver::run_command::{run_run, RunArgs};

#[path = "cli_hook.rs"]
pub mod cli_hook;

#[derive(Subcommand, Debug, Clone)]
pub enum DeconvoluteCommand {
    /// Survey a repository without running its code. No language is selected by default.
    Inventory {
        #[arg(long)]
        root: PathBuf,
        /// Check a language choice against the complete inventory.
        #[arg(long, requires = "file")]
        lang: Option<String>,
        #[arg(long, requires = "lang")]
        file: Vec<String>,
        /// Refuse a different manifest, file or capability inventory.
        #[arg(long)]
        expect_snapshot: Option<String>,
    },
    /// Discover a function's structural leads. Legacy Python mode reads up to 100 files.
    Discover(DiscoverArgs),
    /// List the sites, state writes, function boundaries and declared gaps of a file.
    Analyze {
        #[command(flatten)]
        review: Review,
        #[arg(long)]
        lang: String,
        #[arg(long)]
        source: PathBuf,
        #[arg(long)]
        frame_spec: Option<PathBuf>,
        #[arg(long)]
        out: Option<PathBuf>,
    },
    /// Count the calls among the files of a scope: per file the functions it
    /// declares and its calls to them, and the call edges between functions.
    MeasureScope {
        #[command(flatten)]
        review: Review,
        #[arg(long)]
        lang: String,
        #[arg(long)]
        root: PathBuf,
        /// A file below the root. Repeat per file.
        #[arg(long, required = true)]
        file: Vec<String>,
        #[arg(long)]
        out: Option<PathBuf>,
    },
    /// Compare versions of one behaviour inside stated ranges: a solver on
    /// their modelled expressions, then their own commands on every case.
    BoundCheck {
        /// The target file: solver, symbols, arms and the pairs to compare.
        #[arg(long)]
        target: PathBuf,
        /// A new directory for the queries, answers and the receipt.
        #[arg(long)]
        out: PathBuf,
    },
    /// Write the mutants the language pack gives for a file.
    Mutate {
        #[command(flatten)]
        review: Review,
        #[arg(long)]
        lang: String,
        #[arg(long)]
        source: PathBuf,
        #[arg(long)]
        out_dir: PathBuf,
        #[arg(long)]
        out: Option<PathBuf>,
        /// Write at most this many mutants, chosen by --seed.
        #[arg(long)]
        limit: Option<usize>,
        #[arg(long, default_value_t = 0)]
        seed: u64,
    },
    /// Evaluate mechanical density reduction thresholds.
    Density {
        #[command(flatten)]
        review: Review,
        #[arg(long)]
        lang: String,
        #[arg(long)]
        baseline: PathBuf,
        #[arg(long)]
        candidate: PathBuf,
        #[arg(long)]
        out: Option<PathBuf>,
    },
    /// Check a language pack before it is used.
    AdmitPack(driver_cli::AdmitPackArgs),
    /// Run the project's own tests against every mutant, in copies only.
    Run(RunArgs),
    /// Keep the sites that enough annotation lists agree on.
    MergeAnnotations(crate::adapters::driver::merge::MergeArgs),
    /// Git pre-push hook; enforces complexity budgets only.
    PrePush(cli_hook::PrePushArgs),
    /// Install a pre-push hook that runs the complexity budgets.
    InstallHook(cli_hook::InstallHookArgs),
}

#[derive(Serialize)]
pub struct DensityReceipt {
    pub receipt: &'static str,
    pub lang: String,
    pub baseline: String,
    pub candidate: String,
    /// Compare syntax tree leaves and named syntax nodes in both files.
    pub baseline_size: Size,
    pub candidate_size: Size,
    pub token_reduction_pct: f64,
    pub tokens_removed: usize,
    pub node_reduction_pct: f64,
    /// For information only: lines depend on layout.
    pub line_reduction_pct: f64,
    pub thresholds: DensityThresholds,
    pub passed: bool,
    pub verdict: &'static str,
}

/// What `pass` needs. The percentages are those of the earlier line and
/// statement rule. The minimum reduction went from 50 lines to 400 syntax tree leaves.
#[derive(Serialize)]
pub struct DensityThresholds {
    pub min_token_reduction_pct: f64,
    pub min_tokens_removed: usize,
    pub min_node_reduction_pct: f64,
}

const THRESHOLDS: DensityThresholds = DensityThresholds {
    min_token_reduction_pct: 20.0,
    min_tokens_removed: 400,
    min_node_reduction_pct: 10.0,
};

fn reduction_pct(before: usize, after: usize) -> f64 {
    match before {
        0 => 0.0,
        _ => before.saturating_sub(after) as f64 / before as f64 * 100.0,
    }
}

fn read_text(path: &Path) -> Result<String, String> {
    fs::read_to_string(path).map_err(|e| format!("Cannot read {}: {e}", path.display()))
}

pub fn run(cmd: DeconvoluteCommand) -> Result<u8, String> {
    match cmd {
        DeconvoluteCommand::Inventory {
            root,
            lang,
            file,
            expect_snapshot,
        } => inventory(&root, lang, file, expect_snapshot.as_deref()),
        DeconvoluteCommand::Discover(args) => args.execute(),
        DeconvoluteCommand::Analyze {
            review,
            lang,
            source,
            frame_spec,
            out,
        } => driver_cli::run_analyze(
            review.check(&lang, &[&source])?,
            &source,
            frame_spec.as_deref(),
            out.as_deref(),
        ),
        DeconvoluteCommand::BoundCheck { target, out } => {
            crate::adapters::driver::bound::run_bound_check(&target, &out)
        }
        DeconvoluteCommand::MeasureScope {
            review,
            lang,
            root,
            file,
            out,
        } => driver_cli::run_measure_scope(
            review.scope(&lang, &root, &file)?,
            &root,
            &file,
            out.as_deref(),
        ),
        DeconvoluteCommand::Mutate {
            review,
            lang,
            source,
            out_dir,
            out,
            limit,
            seed,
        } => driver_cli::run_mutate(
            review.check(&lang, &[&source])?,
            &source,
            &out_dir,
            out.as_deref(),
            limit.map(|limit| (limit, seed)),
        ),
        DeconvoluteCommand::Density {
            review,
            lang,
            baseline,
            candidate,
            out,
        } => run_density(
            review.check(&lang, &[&baseline, &candidate])?,
            &baseline,
            &candidate,
            out.as_deref(),
        ),
        DeconvoluteCommand::AdmitPack(args) => driver_cli::run_admit_pack(args),
        DeconvoluteCommand::Run(args) => run_run(args),
        DeconvoluteCommand::MergeAnnotations(args) => {
            crate::adapters::driver::merge::run_merge(args)
        }
        DeconvoluteCommand::PrePush(args) => cli_hook::run_pre_push(args),
        DeconvoluteCommand::InstallHook(args) => cli_hook::run_install_hook(args),
    }
}

/// `deconvolute density`: compare two files by syntax, so that layout
/// cannot change the verdict. Exit 0 pass, 1 marginal, 3 when a file cannot
/// be read or does not parse.
fn run_density(
    lang: &str,
    baseline_path: &Path,
    candidate_path: &Path,
    out: Option<&Path>,
) -> Result<u8, String> {
    let lang = normalize_lang(lang)?;
    let pack = embedded(lang).map_err(|e| e.to_string())?;
    let size = |path: &Path| measure(pack, &path.to_string_lossy(), &read_text(path)?);
    let (before, after) = (size(baseline_path)?, size(candidate_path)?);
    let token_reduction_pct = reduction_pct(before.tokens, after.tokens);
    let tokens_removed = before.tokens.saturating_sub(after.tokens);
    let node_reduction_pct = reduction_pct(before.nodes, after.nodes);
    let passed = token_reduction_pct >= THRESHOLDS.min_token_reduction_pct
        && tokens_removed >= THRESHOLDS.min_tokens_removed
        && node_reduction_pct >= THRESHOLDS.min_node_reduction_pct;

    let receipt = DensityReceipt {
        receipt: "deconvolution-density-v2",
        lang: lang.into(),
        baseline: baseline_path.to_string_lossy().to_string(),
        candidate: candidate_path.to_string_lossy().to_string(),
        baseline_size: before,
        candidate_size: after,
        token_reduction_pct,
        tokens_removed,
        node_reduction_pct,
        line_reduction_pct: reduction_pct(before.lines, after.lines),
        thresholds: THRESHOLDS,
        passed,
        verdict: if passed { "pass" } else { "marginal" },
    };
    emit_json(&receipt, out)?;
    Ok(if passed { 0 } else { 1 })
}

#[derive(clap::Args, Debug, Clone)]
pub struct DiscoverArgs {
    /// Use the component inventory and cross-file review for any admitted language.
    #[arg(long)]
    reviewed: bool,
    /// Trace the reviewed receiver from this test file.
    #[arg(long, requires_all=["reviewed","call_line","expect_snapshot"], conflicts_with_all=["line","source_root","test_root","reference"])]
    caller: Option<String>,
    /// One-based line of the direct method call in the test.
    #[arg(long, requires = "caller")]
    call_line: Option<usize>,
    #[arg(long)]
    lang: String,
    /// Repository root. Other paths are relative to it.
    #[arg(long)]
    root: PathBuf,
    /// Python import root. Repeat for disjoint trees.
    #[arg(long, required_unless_present = "reviewed")]
    source_root: Vec<String>,
    /// Separate test directory. Repeat for disjoint trees.
    #[arg(long)]
    test_root: Vec<String>,
    /// Include a manifest or lock file in the snapshot. Repeat as needed.
    #[arg(long)]
    reference: Vec<String>,
    #[arg(long)]
    file: String,
    #[arg(long)]
    function: String,
    /// One-based declaration line when the name alone is ambiguous.
    #[arg(long)]
    line: Option<usize>,
    /// Refuse a changed inventory before producing suggestions.
    #[arg(long)]
    expect_snapshot: Option<String>,
}

impl DiscoverArgs {
    fn execute(self) -> Result<u8, String> {
        if self.reviewed {
            use crate::scope::discovery::{inventory, survey::Search};
            let inventory = inventory::read(&self.root, self.expect_snapshot.as_deref())?;
            if let (Some(caller), Some(line)) = (self.caller, self.call_line) {
                let report = inventory::route::discover(
                    &inventory,
                    normalize_lang(&self.lang)?,
                    &caller,
                    line,
                    &self.file,
                    &self.function,
                )?;
                emit_json(&report, None)?;
                return Ok(0);
            }
            let search = Search {
                language: normalize_lang(&self.lang)?,
                sources: &self.source_root,
                tests: &self.test_root,
                references: &self.reference,
            };
            emit_json(
                &search.discover(&inventory, &self.file, &self.function, self.line)?,
                None,
            )?;
            return Ok(0);
        }
        if self.lang != "python" {
            // Discovery v1 used a Python-only clap value parser. Its diagnostic
            // is part of the compatibility fixtures, including both newlines.
            return Err(format!(
                "invalid value '{}' for '--lang <LANG>'\n  [possible values: python]\n\nFor more information, try '--help'.",
                self.lang
            ));
        }
        let inventory = crate::scope::discovery::Inventory::read(
            &self.root,
            &self.source_root,
            &self.test_root,
            &self.reference,
        )
        .map_err(|e| e.to_string())?;
        let report = inventory
            .discover(
                &self.file,
                &self.function,
                self.line,
                self.expect_snapshot.as_deref(),
            )
            .map_err(|e| e.to_string())?;
        emit_json(&report, None)?;
        Ok(0)
    }
}

fn inventory(
    root: &Path,
    lang: Option<String>,
    files: Vec<String>,
    expected: Option<&str>,
) -> Result<u8, String> {
    let report = crate::scope::discovery::inventory::read(root, expected)?;
    if let Some(name) = lang {
        let language = normalize_lang(&name)?;
        for path in files {
            report.select(&path, language)?;
        }
    }
    emit_json(&report, None)?;
    Ok(0)
}
