// Disposable scheduler for a trusted, externally reviewed observer contract.
use serde::Deserialize;
use serde_json::{json, Value};
use std::collections::BTreeMap;
use std::fs;
use std::process::Command;

type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;
const Z3: &str = "5def71f04f8df16e633c084f611a7cd9fbe633cd87d5016e980ee18949e769b5";

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Contract {
    language: String,
    suffix: String,
    inputs: BTreeMap<String, Vec<String>>,
    edges: Vec<[String; 4]>,
    required: Vec<String>,
    sites: BTreeMap<String, Vec<(String, String)>>,
    domain: Value,
    adapter: String,
    ordinary: Vec<String>,
}

fn run(name: &str, args: &[&str]) -> Result<String> {
    let output = Command::new(name).args(args).output()?;
    if !output.status.success() {
        return Err(String::from_utf8_lossy(&output.stderr).to_string().into());
    }
    Ok(String::from_utf8(output.stdout)?.trim_end().to_owned())
}

fn snapshot() -> Result<String> {
    if !run("git", &["status", "--porcelain", "--untracked-files=all"])?.is_empty() {
        return Err("dirty checkout".into());
    }
    run("git", &["rev-parse", "HEAD"])
}

fn inputs(contract: &Contract, issues: &mut Vec<String>) -> Result<Value> {
    let mut actual = BTreeMap::new();
    for row in run("git", &["ls-tree", "HEAD"])?.lines() {
        let (meta, path) = row.split_once('\t').ok_or("tree")?;
        let oid = meta.split_whitespace().last().ok_or("object")?;
        actual.insert(path.to_owned(), oid.to_owned());
        if !contract.inputs.contains_key(path) {
            issues.push(format!("unreviewed input {path}"));
        }
    }
    for (path, allowed) in &contract.inputs {
        if !actual.get(path).is_some_and(|id| allowed.contains(id)) {
            issues.push(format!("unqualified input {path}"));
        }
    }
    Ok(json!(actual))
}

fn graph(contract: &Contract, issues: &mut Vec<String>) -> Result<Value> {
    let files = run("git", &["ls-tree", "-r", "--name-only", "HEAD"])?;
    let mut args = vec![
        "deconvolute",
        "measure-scope",
        "--lang",
        &contract.language,
        "--root",
        ".",
    ];
    for path in files.lines().filter(|p| p.ends_with(&contract.suffix)) {
        args.extend(["--file", path]);
    }
    let scope: Value = serde_json::from_str(&run("core", &args)?)?;
    let edges = scope["edges"].as_array().ok_or("scope edges")?;
    for edge in &contract.edges {
        if !edges.contains(&json!(edge)) {
            issues.push(format!("missing call {edge:?}"));
        }
    }
    Ok(scope)
}

fn locate(path: &str, marker: &str) -> Result<Value> {
    let source = run("git", &["show", &format!("HEAD:{path}")])?;
    let lines: Vec<_> = source
        .lines()
        .enumerate()
        .filter(|(_, line)| line.contains(marker))
        .map(|(index, line)| json!([index + 1, line.trim()]))
        .collect();
    if lines.is_empty() {
        return Err("missing site".into());
    }
    Ok(json!({"file":path,"lines":lines}))
}

fn observations(contract: &Contract, issues: &mut Vec<String>) -> Value {
    let mut evidence = BTreeMap::new();
    for name in &contract.required {
        let mut found = Vec::new();
        for (path, marker) in contract.sites.get(name).into_iter().flatten() {
            match locate(path, marker) {
                Ok(site) => found.push(site),
                Err(_) => issues.push(format!("{name}: missing {path} {marker}")),
            }
        }
        if found.is_empty() {
            issues.push(format!("unmapped {name}"));
        }
        evidence.insert(name, found);
    }
    json!(evidence)
}

fn plan(contract: &Contract) -> Result<Value> {
    let base = snapshot()?;
    let mut issues = Vec::new();
    let inventory = inputs(contract, &mut issues)?;
    let scope = graph(contract, &mut issues)?;
    let evidence = observations(contract, &mut issues);
    if snapshot()? != base || contract.required.is_empty() {
        return Err("unstable or empty contract".into());
    }
    let supported = issues.is_empty();
    Ok(json!({
        "base":base, "inputs":inventory, "scope":scope, "observations":evidence,
        "ordinary":contract.ordinary, "domain":contract.domain, "issues":issues,
        "comparison":"ordered public histories", "solver_sha256":Z3,
        "classification":if supported {"supported"} else {"unsupported"},
        "smt":if supported {"required"} else {"withheld"},
        "adapter":supported.then_some(&contract.adapter)
    }))
}

fn preflight(solver: &str) -> Result<&'static str> {
    let digest = run("sha256sum", &[solver])?;
    if digest.split_whitespace().next() != Some(Z3) {
        return Err("solver hash mismatch".into());
    }
    run(solver, &["--version"])?;
    Ok("ready")
}

fn main() -> Result<()> {
    let args: Vec<_> = std::env::args().skip(1).collect();
    let [profile, solver, prior] = args.as_slice() else {
        return Err("usage: schedule contract solver previous-plan-or-dash".into());
    };
    let contract: Contract = serde_json::from_slice(&fs::read(profile)?)?;
    let selected = plan(&contract)?;
    println!("{}", serde_json::to_string_pretty(&selected)?);
    if prior != "-" && selected != serde_json::from_slice::<Value>(&fs::read(prior)?)? {
        eprintln!("stale plan: reclassify");
        std::process::exit(4);
    }
    if selected["smt"] != "required" {
        eprintln!("comparison withheld: ordinary checks available");
        std::process::exit(3);
    }
    if let Err(reason) = preflight(solver) {
        eprintln!("blocked before edit: {reason}. Restore Z3 {Z3} with bash docs/research/2026-12-14/sg28/setup.sh in a fresh TRIAL.");
        std::process::exit(2);
    }
    eprintln!("ready");
    Ok(())
}
