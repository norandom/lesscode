//! Recompute the whole replacement using the production Rust grammar and
//! joint call graph. Fixture and native implementation costs stay separate.
use super::installed::{install, output};
use super::{effects, run, snapshot, verify_full_snapshot, BASE, REPAIR};
use lesscode_core::adapters::driver::{measure::measure, registry::embedded};
use serde_json::{json, Value};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;

fn inventory(root: &Path) -> Vec<PathBuf> {
    let mut files: Vec<_> = fs::read_dir(root.join("model/src"))
        .unwrap()
        .map(|entry| entry.unwrap().path().strip_prefix(root).unwrap().to_owned())
        .collect();
    files.sort();
    assert_eq!(files.len(), 20);
    assert!(files.iter().all(|p| p.extension().unwrap() == "rs"));
    files
}

fn scope(binary: &Path, root: &Path, label: &str) -> Value {
    let mut command = Command::new(binary);
    command.current_dir(root).args([
        "deconvolute",
        "measure-scope",
        "--lang",
        "rust",
        "--root",
        ".",
    ]);
    let mut tokens = 0;
    let mut nodes = 0;
    let mut lines = 0;
    let mut sizes = json!({});
    for path in inventory(root) {
        command.arg("--file").arg(&path);
        let source = fs::read_to_string(root.join(&path)).unwrap();
        let name = path.to_str().unwrap();
        let size = measure(embedded("rust").unwrap(), name, &source).unwrap();
        tokens += size.tokens;
        nodes += size.nodes;
        lines += source.lines().count();
        sizes[name] = json!(size);
    }
    let report: Value = serde_json::from_str(&run(&mut command).unwrap()).unwrap();
    assert_eq!(report["files"].as_object().unwrap().len(), 20);
    let summary = json!({"tokens":tokens,"nodes":nodes,"physical_lines":lines,"edges":report["total"]["edges"]});
    let receipt = json!({"summary":summary,"sizes":sizes,"joint":report});
    fs::write(
        output().join(format!("{label}-cost.json")),
        receipt.to_string(),
    )
    .unwrap();
    println!("{label} {summary}");
    summary
}

fn density(binary: &Path, before: &Path, after: &Path) {
    let result = Command::new(binary)
        .args(["deconvolute", "density", "--lang", "rust", "--baseline"])
        .arg(before)
        .arg("--candidate")
        .arg(after)
        .output()
        .unwrap();
    assert_eq!(result.status.code(), Some(1), "{result:?}");
    let row: Value = serde_json::from_slice(&result.stdout).unwrap();
    assert_eq!(row["verdict"], "marginal");
    assert_eq!(row["tokens_removed"], 22);
    assert_eq!(
        row["thresholds"],
        json!({"min_token_reduction_pct":20.0,"min_tokens_removed":400,"min_node_reduction_pct":10.0})
    );
    fs::write(output().join("density.json"), result.stdout).unwrap();
}

#[test]
#[ignore = "requires a verified full project and installed publication"]
fn cost_audit() {
    let full = PathBuf::from(std::env::var_os("SG56_FULL").unwrap());
    verify_full_snapshot(&full);
    let trial = effects::project();
    let binary = install(&trial.0);
    let original = snapshot(&trial.0, BASE);
    let repair = snapshot(&trial.0, REPAIR);
    let path = "model/src/measure.rs";
    let candidate = trial.0.join("candidate");
    let file = candidate.join(path);
    fs::create_dir_all(file.parent().unwrap()).unwrap();
    for name in inventory(&full) {
        fs::copy(full.join(&name), candidate.join(name)).unwrap();
    }
    assert_eq!(fs::read_to_string(&file).unwrap(), original);
    assert_eq!(original.matches("above(").count(), 4);
    assert_eq!(original.matches("at_least(").count(), 3);
    assert_eq!(repair.matches("compare_share(").count(), 6);
    assert_eq!(repair.matches(").is_gt()").count(), 3);
    assert_eq!(repair.matches(").is_ge()").count(), 2);
    fs::write(&file, repair).unwrap();
    let installed = trial.0.join("installed-check");
    super::matrix::unpack("repair", &installed);
    assert_eq!(
        fs::read(installed.join("src/measure.rs")).unwrap(),
        fs::read(&file).unwrap()
    );
    let before = scope(&binary, &full, "before");
    let after = scope(&binary, &candidate, "after");
    assert_eq!(
        before,
        json!({"tokens":28701,"nodes":22417,"physical_lines":4252,"edges":354})
    );
    assert_eq!(
        after,
        json!({"tokens":28679,"nodes":22400,"physical_lines":4247,"edges":352})
    );
    density(&binary, &full.join(path), &file);
}
