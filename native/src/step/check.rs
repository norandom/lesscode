//! `step check`: one answer for a step. The checks that need no run come
//! first; the project's tests and the planted faults follow only if those
//! pass. Every check is in the verdict with its result.

use super::attempt::Attempt;
use super::check_page::CheckWatch;
use super::check_runs::judge_by_runs;
use super::check_show::begin;
use super::context::Context;
use super::plan_show::{PageArgs, Showing};
use super::trees::{changed_paths, commit_changes};
use super::verdict::{Verdict, ACCEPTED};
use crate::adapter_traits::FrameSpec;
use crate::adapters::driver::analysis::{analyse, outside_frame};
use crate::adapters::driver::measure::measure;
use crate::adapters::driver::pack::Pack;
use crate::adapters::driver::registry::embedded;
use std::path::PathBuf;
use std::sync::Arc;

/// Arguments of `step check`.
#[derive(clap::Args, Clone, Debug)]
pub struct CheckArgs {
    /// The step declaration, relative to the repository root.
    #[arg(long)]
    pub declaration: String,
    /// The repository.
    #[arg(long, default_value = ".")]
    pub repo: PathBuf,
    /// External work directory. For reviewed checks use the plan directory
    /// containing obligation.json.
    #[arg(long)]
    pub work: PathBuf,
    /// Copies to run at once.
    #[arg(long)]
    pub workers: Option<usize>,
    #[command(flatten)]
    pub show: PageArgs,
    /// Numbers of the state and local-complexity lenses, measured elsewhere, to show on the page.
    #[arg(long, value_name = "FILE")]
    pub measures: Option<PathBuf>,
    /// Record the editing agent's reason to retain the current version.
    #[arg(long)]
    pub retain_reason: Option<String>,
}

fn short(hash: &str) -> &str {
    &hash[..hash.len().min(7)]
}

/// Files the step changes that are neither in scope, nor tests, nor its own.
fn outside_scope(context: &Context) -> Result<Vec<String>, String> {
    // Additional files are covered only by a pinned, mandatory crossing.
    // The ordered plan validates the roles and both reviewed transformations.
    let review = if super::review_anchor::required() {
        super::declaration::Review::select(context)?
    } else {
        None
    };
    let changed = changed_paths(&context.base_tree, &context.step_tree);
    let stray = changed
        .into_iter()
        .filter(|p| !context.is_judged(p) && !context.is_own(p));
    Ok(stray
        .filter(|p| {
            !review.as_ref().is_some_and(|r| {
                r.pairs
                    .iter()
                    .any(|pair| pair.crossing && pair.location == *p)
            })
        })
        .map(|p| format!("{p} is changed and is outside the scope"))
        .collect())
}

/// Commits that change tests and code under test together: a pin in such a
/// commit was never shown against the code as it was.
fn mixed_commits(context: &Context) -> Result<Vec<String>, String> {
    let (base, step) = (&context.revisions.base, &context.revisions.step);
    let declaration = &context.declaration;
    let mut reasons = Vec::new();
    for (commit, paths) in commit_changes(&context.repo, base, step)? {
        let test = paths.iter().find(|p| declaration.is_test_path(p));
        let code = paths.iter().find(|p| declaration.scope.contains(p));
        if let (Some(test), Some(code)) = (test, code) {
            reasons.push(format!(
                "commit {} changes tests ({test}) and code under test ({code}) together",
                short(&commit)
            ));
        }
    }
    Ok(reasons)
}

/// Compare syntax tree leaves and named syntax nodes across the scope.
/// Give a reason when the leaf count grows more than the declaration allows.
fn size(context: &Context, pack: &Pack, verdict: &mut Verdict) -> Result<Vec<String>, String> {
    for (side, tree) in [&context.base_tree, &context.step_tree].iter().enumerate() {
        for file in &context.declaration.scope {
            let text = context.text(tree, file)?;
            if !text.is_empty() {
                let measured = measure(pack, file, &text)?;
                verdict.size.tokens[side] += measured.tokens;
                verdict.size.nodes[side] += measured.nodes;
            }
        }
    }
    let [before, after] = verdict.size.tokens;
    let allowed = context.declaration.max_token_growth;
    let grows = after > before + allowed;
    let reason = format!(
        "the scope grows from {before} to {after} syntax tree leaves but the declaration allows {allowed} more"
    );
    Ok(grows.then_some(reason).into_iter().collect())
}

/// State writes of the step that a declared frame specification does not allow.
fn outside_the_frame(context: &Context, pack: &Pack) -> Result<Vec<String>, String> {
    let Some(path) = &context.declaration.frame_spec else {
        return Ok(Vec::new());
    };
    let text = context.text(&context.step_tree, path)?;
    let spec: FrameSpec = serde_json::from_str(&text)
        .map_err(|e| format!("{path} is not a frame specification: {e}"))?;
    let mut reasons = Vec::new();
    for file in &context.declaration.scope {
        let source = context.text(&context.step_tree, file)?;
        let writes = analyse(pack, file, &source)?.write_sites;
        let outside = outside_frame(&writes, &spec);
        reasons.extend(
            outside
                .into_iter()
                .map(|site| format!("{site} writes state outside the declared frame")),
        );
    }
    Ok(reasons)
}

/// Exit 0 accepted, 1 refused, 2 not judged. Bad input, including work on
/// disk that is not committed, is an error (exit 3) and writes no verdict.
pub fn run_check(args: CheckArgs) -> Result<u8, String> {
    let (context, attempt) = Attempt::prepare(&args)?;
    if args
        .retain_reason
        .as_ref()
        .is_some_and(|s| s.trim().is_empty() || attempt.is_none())
    {
        return Err("--retain-reason requires a reviewed step and a nonempty reason".into());
    }
    if attempt.is_some() {
        crate::adapters::driver::workspace::check_separate(&context.repo, &args.work)?;
    }
    let pack = embedded(&context.declaration.language).map_err(|e| e.to_string())?;
    let showing = begin(&args, &context, pack)?;
    let watch = showing.as_ref().map(Showing::watch);
    let ran = check(&args, &context, pack, watch.as_ref(), attempt);
    if let (Err(why), Some(watch)) = (&ran, &watch) {
        watch.failed(why);
    }
    showing.into_iter().for_each(Showing::end);
    ran
}

/// The check itself. Whoever shows the run is told what happens in it.
fn check(
    args: &CheckArgs,
    context: &Context,
    pack: &Pack,
    watch: Option<&Arc<CheckWatch>>,
    attempt: Option<Attempt>,
) -> Result<u8, String> {
    let mut verdict = Verdict::new(context);
    let (base, step) = (&context.revisions.base, &context.revisions.step);
    verdict.pass(
        "declaration and revisions",
        format!("base {}, step {}", short(base), short(step)),
    );
    verdict.settle(
        "changes stay in scope",
        outside_scope(context)?,
        "only scope, tests and the step's own files change",
    );
    verdict.settle(
        "pins apart from the change",
        mixed_commits(context)?,
        "no commit changes tests and code under test together",
    );
    let grown = size(context, pack, &mut verdict)?;
    verdict.settle("size", grown, "within the declared growth");
    verdict.settle(
        "state frame",
        outside_the_frame(context, pack)?,
        "no state write outside the declared frame, or none declared",
    );
    if let Some(attempt) = attempt {
        super::reviewed_check::judge(context, args, &attempt, &mut verdict, |local, verdict| {
            judge_by_runs(context, pack, local, verdict, watch)
        })?;
    } else {
        if verdict.result == ACCEPTED {
            judge_by_runs(context, pack, args, &mut verdict, watch)?;
        }
        verdict.write(context)?;
    }
    if let Some(watch) = watch {
        watch.close(context, &verdict);
    }
    println!("step {}: {}", verdict.step, verdict.result);
    if let Some(comparison) = &verdict.comparison {
        println!(
            "{}: {} (attempt {})",
            if super::review_anchor::required() {
                "observations"
            } else {
                "required solver"
            },
            comparison["status"].as_str().unwrap_or_default(),
            comparison["run"].as_str().unwrap_or_default()
        );
        println!(
            "repair handoff: {} (comparison.handoff)",
            context.declaration.outputs.verdict
        );
    }
    for reason in &verdict.reasons {
        println!("  {reason}");
    }
    Ok(verdict.exit_code())
}
