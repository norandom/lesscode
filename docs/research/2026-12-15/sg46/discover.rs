// Single-package discovery experiment. The target function is a user input.
use serde_json::{json, Value};
use std::collections::BTreeMap;
use std::process::Command;

type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;

fn run(tool: &str, args: &[&str]) -> Result<String> {
    let output = Command::new(tool).args(args).output()?;
    if !output.status.success() {
        return Err(String::from_utf8_lossy(&output.stderr).into_owned().into());
    }
    Ok(String::from_utf8(output.stdout)?)
}

fn snapshot() -> Result<String> {
    if !run("git", &["status", "--porcelain", "--untracked-files=all"])?.is_empty() {
        return Err("dirty checkout".into());
    }
    Ok(run("git", &["rev-parse", "HEAD"])?.trim().to_owned())
}

fn integration(root: &str) -> Result<String> {
    let meta: Value = serde_json::from_str(&run(
        "cargo",
        &[
            "metadata",
            "--locked",
            "--offline",
            "--no-deps",
            "--format-version",
            "1",
        ],
    )?)?;
    let packages = meta["packages"].as_array().ok_or("packages")?;
    if packages.len() != 1 || meta["workspace_root"] != root {
        return Err("package layout".into());
    }
    let mut tests = Vec::new();
    for target in packages[0]["targets"].as_array().ok_or("targets")? {
        let path = target["src_path"].as_str().ok_or("source")?;
        let name = target["name"].as_str().ok_or("name")?;
        match target["kind"][0].as_str() {
            Some("test") if path == format!("{root}/tests/{name}.rs") => tests.push(name),
            Some("lib" | "bin") if path.starts_with(&format!("{root}/src/")) => (),
            _ => return Err("unsupported target".into()),
        }
    }
    match tests.as_slice() {
        [name] => Ok(name.to_string()),
        _ => Err("integration target count".into()),
    }
}

fn inventory() -> Result<Vec<String>> {
    let tracked = run("git", &["ls-tree", "-r", "--name-only", "HEAD"])?;
    let mut files = Vec::new();
    for path in tracked.lines() {
        match path {
            "Cargo.toml" | "Cargo.lock" | ".gitignore" => (),
            p if p.starts_with("tests/") && p.ends_with(".rs") => (),
            p if p.starts_with("src/") && p.ends_with(".rs") => files.push(p.to_owned()),
            _ => return Err("unsupported path".into()),
        }
    }
    if files.is_empty() {
        return Err("missing sources".into());
    }
    Ok(files)
}

fn filter(files: &[String], seed: &str) -> Result<BTreeMap<String, Vec<String>>> {
    let mut args = vec![
        "deconvolute",
        "measure-scope",
        "--lang",
        "rust",
        "--root",
        ".",
    ];
    for file in files {
        args.extend(["--file", file]);
    }
    let graph: Value = serde_json::from_str(&run("core", &args)?)?;
    let mut functions = BTreeMap::new();
    let mut count = 0;
    for file in files {
        let names = graph["files"][file]["names"]
            .as_array()
            .ok_or("unmeasured")?;
        let selected: Vec<_> = names
            .iter()
            .filter(|n| *n == seed)
            .map(|_| seed.to_owned())
            .collect();
        count += selected.len();
        functions.insert(file.clone(), selected);
    }
    if count != 1 {
        return Err("seed count".into());
    }
    Ok(functions)
}

fn main() -> Result<()> {
    let seed = std::env::args().nth(1).ok_or("function")?;
    let root = std::env::current_dir()?;
    let root = root.to_str().ok_or("root")?;
    let head = snapshot()?;
    let test = integration(root)?;
    let files = inventory()?;
    let functions = filter(&files, &seed)?;
    if snapshot()? != head {
        return Err("snapshot changed".into());
    }
    println!(
        "{}",
        json!({
            "language":"rust", "source_root":root, "files":files, "functions":functions,
            "test_paths":["tests/"], "test":["cargo","nextest","run","--locked","--test",test],
            "timeout_floor_s":60, "timeout_ceiling_s":240, "workers":1,
            "invalid_output_patterns":["could not compile"], "runner_evidence_patterns":["Summary ["]
        })
    );
    Ok(())
}
