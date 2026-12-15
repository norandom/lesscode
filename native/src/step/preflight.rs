//! Check local solver availability only after the obligation is durable.
use super::plan::PlanArgs;
use crate::adapters::driver::solver::{Solver, Z3_SHA256, Z3_VERSION};
use serde::Serialize;
use serde_json::Value;
use std::path::Path;

#[derive(Serialize)]
#[serde(tag = "status", rename_all = "lowercase")]
pub(super) enum Preflight {
    Verified { solver: Solver },
    Blocked { reason: String, retry: String },
}

fn quote(path: &Path) -> String {
    format!("'{}'", path.to_string_lossy().replace('\'', "'\\''"))
}

fn retry(args: &PlanArgs, work: &Path) -> String {
    let dir = (1..)
        .map(|i| work.join(format!("retry-{i}")))
        .find(|path| !path.exists())
        .expect("an unused retry directory");
    let workers = args
        .workers
        .map(|n| format!(" --workers {n}"))
        .unwrap_or_default();
    let mut protection = String::new();
    if let Some(id) = &args.protect_refusal {
        protection.push_str(&format!(" --protect-refusal {}", quote(Path::new(id))));
    }
    if let Some(input) = &args.minimized_input {
        protection.push_str(&format!(" --minimized-input {}", quote(Path::new(input))));
    }
    let declaration = args.declaration.as_deref().expect("reviewed plan");
    format!(
        "lesscode-core step plan --repo {} --declaration {} --work {} --out {}{workers}{protection} --solver-path '/absolute/path/to/z3'",
        quote(&args.repo), quote(Path::new(declaration)), quote(&dir), quote(&dir.join("plan.json"))
    )
}

fn verify(path: Option<&Path>, work: &Path) -> Result<Solver, String> {
    let path = path.ok_or("no --solver-path supplied")?;
    let out = work.join("solver");
    std::fs::create_dir(&out).map_err(|e| format!("{}: {e}", out.display()))?;
    Solver::preflight(path, &out)
}

impl Preflight {
    pub fn check(args: &PlanArgs, obligation: &Value) -> Self {
        let work = args.work.parent().expect("reviewed fault directory");
        eprintln!(
            "Required solver domain and exclusions: {}",
            obligation["domain"]
        );
        if obligation["effects"].is_null() {
            eprintln!("The required solver comparison lacks verified coverage.");
            for pair in obligation["pairs"].as_array().expect("pair inventory") {
                eprintln!(
                    "{}: {} ({})",
                    pair["location"], pair["reason"], pair["observations"]
                );
            }
        }
        match verify(args.solver_path.as_deref(), work) {
            Ok(solver) => Self::Verified { solver },
            Err(reason) => {
                let retry = retry(args, work);
                eprintln!("Required solver preflight blocked: {reason}. Supply the Linux x64 build {Z3_VERSION} (SHA-256 {Z3_SHA256}). Replace /absolute/path/to/z3 and retry:\n{retry}");
                Self::Blocked { reason, retry }
            }
        }
    }
}
