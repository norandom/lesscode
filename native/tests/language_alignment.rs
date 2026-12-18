//! Public CLI controls for the reviewed scope.
use serde_json::Value;
use std::{
    fs,
    path::PathBuf,
    process::{Command, Output},
};
struct Repo(PathBuf);
impl Repo {
    fn new(label: &str) -> Self {
        let path =
            std::env::temp_dir().join(format!("lesscode-alignment-{label}-{}", std::process::id()));
        fs::create_dir(&path).unwrap();
        Self(path)
    }
    fn put(&self, path: &str, data: &str) {
        let full = self.0.join(path);
        fs::create_dir_all(full.parent().unwrap()).unwrap();
        fs::write(full, data).unwrap();
    }
    fn cli(&self, args: &[&str]) -> Output {
        Command::new(env!("CARGO_BIN_EXE_lesscode-core"))
            .arg("deconvolute")
            .args(args)
            .current_dir(&self.0)
            .output()
            .unwrap()
    }
    fn ok(&self, args: &[&str]) -> Value {
        let output = self.cli(args);
        assert!(
            output.status.success(),
            "{}",
            String::from_utf8_lossy(&output.stderr)
        );
        serde_json::from_slice(&output.stdout).unwrap()
    }
    fn inventory(&self) -> Value {
        self.ok(&["inventory", "--root", "."])
    }
}
impl Drop for Repo {
    fn drop(&mut self) {
        fs::remove_dir_all(&self.0).unwrap();
    }
}
#[test]
fn survey_is_read_only_and_preserves_parent_conflicts_and_dual_roles() {
    let repo = Repo::new("context");
    repo.put(
        "package.json",
        r#"{"type":"commonjs","scripts":{"prepare":"touch EXECUTED"}}"#,
    );
    repo.put("src/item.js", "export const item = 1;");
    repo.put("Cargo.toml", "[[bin]]\nname='app'\npath='src/app.rs'\n");
    repo.put("build.rs", r#"fn main(){panic!("do not execute")}"#);
    repo.put("src/lib.rs", "fn f() {}\n#[cfg(test)] mod tests {}");
    repo.put(
        "tools/nested/package.json",
        r#"{"type":"module","bin":{"app":"./dist/run"}}"#,
    );
    repo.put(
        "tools/nested/dist/run",
        "#!/usr/bin/env node\nimport './program.js';",
    );
    repo.put("tests/test_other.py", "raise Exception()");
    repo.put(
        "app/src/Main.java",
        "public class Main {public static void main(String[] args) {}}",
    );
    repo.put("node_modules/ignored/tool.js", "bad");
    let first = repo.inventory();
    assert_eq!(first, repo.inventory());
    let files = &first["files"];
    assert_eq!(
        files["Cargo.toml"]["targets"]["bin"][0]["path"],
        "src/app.rs"
    );
    let conflict = repo.cli(&[
        "inventory",
        "--root",
        ".",
        "--lang",
        "ts",
        "--file",
        "src/item.js",
    ]);
    assert!(!conflict.status.success());
    assert!(String::from_utf8_lossy(&conflict.stderr).contains("src/item.js"));
    assert_eq!(files["src/item.js"]["module"], "commonjs");
    assert!(files["src/item.js"]["conflict"]
        .as_str()
        .unwrap()
        .contains("package.json"));
    assert_eq!(
        files["src/lib.rs"]["roles"],
        serde_json::json!(["source", "test"])
    );
    assert_eq!(files["src/lib.rs"]["operations"]["execution"], "unverified");
    let bin = &files["tools/nested/dist/run"];
    assert_eq!(bin["module"], "module");
    assert_eq!(bin["context"][0], "tools/nested/package.json");
    assert_eq!(
        bin["roles"],
        serde_json::json!(["source", "entry", "tooling", "generated candidate"])
    );
    assert_eq!(files["app/src/Main.java"]["roles"][1], "entry");
    assert!(first["exclusions"]["node_modules"].is_string());
    assert!(!repo.0.join("EXECUTED").exists());
    repo.put("package.json", r#"{"type":"module"}"#);
    let stale = repo.cli(&[
        "inventory",
        "--root",
        ".",
        "--expect-snapshot",
        first["snapshot"].as_str().unwrap(),
    ]);
    assert!(!stale.status.success());
    assert!(String::from_utf8_lossy(&stale.stderr).contains("stale"));
    assert!(repo.inventory()["files"]["src/item.js"]["conflict"].is_null());
}

#[test]
fn registry_preserves_aliases_no_language_default_and_unavailable_dialects() {
    let repo = Repo::new("aliases");
    repo.put("a.py", "def f(): pass");
    repo.put("a.pyi", "def f(): ...");
    repo.put("a.zz", "unknown");
    let inventory = repo.inventory();
    assert_eq!(
        inventory["files"]["a.zz"]["operations"]["analysis"],
        "unsupported"
    );
    assert_eq!(
        inventory["files"]["a.pyi"]["operations"]["analysis"],
        "partial"
    );
    assert_eq!(
        inventory["files"]["a.py"]["operations"]["analysis"],
        "supported"
    );
    let analyze = |lang: &str| repo.ok(&["analyze", "--lang", lang, "--source", "a.py"]);
    assert_eq!(analyze("PY"), analyze("python"));
    assert!(!repo.cli(&["analyze", "--source", "a.py"]).status.success());
}

#[cfg(unix)]
#[test]
fn inventory_rejects_symlinks() {
    let repo = Repo::new("symlinks");
    std::os::unix::fs::symlink("..", repo.0.join("outside")).unwrap();
    let result = repo.cli(&["inventory", "--root", "."]);
    assert!(!result.status.success());
    assert!(String::from_utf8_lossy(&result.stderr).contains("symlink"));
}

impl Repo {
    fn reviewed(&self, args: &[&str], review: &Value) -> Output {
        let mut command = args.to_vec();
        command.extend([
            "--review-root",
            ".",
            "--expect-snapshot",
            review["snapshot"].as_str().unwrap(),
        ]);
        self.cli(&command)
    }
}
#[test]
fn javascript_has_its_own_parser_and_pack_and_requires_review() {
    let repo = Repo::new("independent");
    repo.put("package.json", r#"{"type":"module"}"#);
    let common =
        "export function f(x) { if (x) { x.count++; throw Error('failed'); } return g(x, 1); }";
    repo.put("a.js", common);
    repo.put("a.ts", common);
    let js = ["analyze", "--lang", "js", "--source", "a.js"];
    assert!(!repo.cli(&js).status.success());
    let review = repo.inventory();
    let result = repo.reviewed(&js, &review);
    assert!(
        result.status.success(),
        "{}",
        String::from_utf8_lossy(&result.stderr)
    );
    let report: Value = serde_json::from_slice(&result.stdout).unwrap();
    let ts = repo.ok(&["analyze", "--lang", "ts", "--source", "a.ts"]);
    assert_eq!(report["lang"], "javascript");
    assert_ne!(report["pack_sha256"], ts["pack_sha256"]);
    for kind in [
        "branch_condition",
        "failure_state",
        "state_write",
        "call_argument",
        "pure_shell_boundary",
    ] {
        assert!(
            report["sites"]
                .as_array()
                .unwrap()
                .iter()
                .any(|s| s["kind"] == kind),
            "{kind} {report}"
        );
    }
    repo.put("a.js", "export type Data = { count: number };");
    repo.put("a.ts", "export type Data = { count: number };");
    assert!(!repo.reviewed(&js, &repo.inventory()).status.success());
    assert!(
        repo.ok(&["analyze", "--lang", "ts", "--source", "a.ts"])["passed"]
            .as_bool()
            .unwrap()
    );
    assert!(lesscode_core::adapters::driver::tree::grammar("not-a-grammar").is_err());
}

#[test]
fn a_smaller_measurement_root_cannot_hide_a_parent_or_write_after_a_change() {
    let repo = Repo::new("parent");
    repo.put("package.json", r#"{"type":"commonjs"}"#);
    repo.put("src/item.js", "export function item(x) { return x === 1; }");
    let measure = [
        "measure-scope",
        "--lang",
        "javascript",
        "--root",
        "src",
        "--file",
        "item.js",
    ];
    let result = repo.reviewed(&measure, &repo.inventory());
    assert!(!result.status.success());
    assert!(String::from_utf8_lossy(&result.stderr).contains("package.json"));
    repo.put("src/package.json", r#"{"type":"module"}"#);
    let snapshot = repo.inventory();
    assert!(repo.reviewed(&measure, &snapshot).status.success());
    repo.put("src/package.json", r#"{"type":"commonjs"}"#);
    let mutate = [
        "mutate",
        "--lang",
        "js",
        "--source",
        "src/item.js",
        "--out-dir",
        "mutants",
    ];
    assert!(!repo.reviewed(&mutate, &snapshot).status.success());
    assert!(!repo.0.join("mutants").exists());
    assert!(!repo.reviewed(&measure, &repo.inventory()).status.success());
}

#[test]
fn import_only_modules_and_launchers_retain_located_dependencies() {
    let repo = Repo::new("imports");
    repo.put(
        "package.json",
        r#"{"type":"module","bin":{"app":"./bin/run"}}"#,
    );
    let launcher = "#!/usr/bin/env node\nimport main from '../main.js';";
    repo.put("bin/run", launcher);
    repo.put("main.js", "export default function main() { return 1; }");
    repo.put("imports.js","import './main.js';\nimport f from './main.js';\nimport * as other from './main.js';\nimport {missing} from './missing.js';");
    let inventory = repo.inventory();
    let files = &inventory["files"];
    let edges = files["imports.js"]["modules"]["dependencies"]
        .as_array()
        .unwrap();
    for (i, kind) in ["side-effect", "default", "namespace", "named"]
        .iter()
        .enumerate()
    {
        assert_eq!(edges[i]["kind"], *kind);
        assert_eq!(edges[i]["line"], i + 1);
    }
    assert!(edges[3]["target"].is_null());
    let bin = &files["bin/run"]["modules"];
    assert_eq!(bin["dependencies"][0]["target"], "main.js");
    assert_eq!(bin["copies"][0], "bin/run");
    assert!(!repo
        .reviewed(
            &["analyze", "--lang", "js", "--source", "bin/run"],
            &inventory
        )
        .status
        .success());
    repo.put("main.js", "export function broken( {");
    let malformed = repo.inventory();
    assert!(malformed["files"]["main.js"]["conflict"]
        .as_str()
        .unwrap()
        .contains("parse"));
    fs::remove_file(repo.0.join("main.js")).unwrap();
    assert!(repo.inventory()["files"]["bin/run"]["modules"]["dependencies"][0]["target"].is_null());
}

#[test]
fn launcher_copy_is_checked_in_its_own_package() {
    let repo = Repo::new("copies");
    repo.put("package.json", r#"{"type":"module","bin":"dist/run"}"#);
    let launcher = "#!/usr/bin/env node\nimport './dep.js';";
    repo.put("src/run", launcher);
    repo.put("src/dep.js", "export const x = 1;");
    let gaps = || repo.inventory()["files"]["src/run"]["modules"]["gaps"].to_string();
    assert!(gaps().contains("missing declared launcher"));
    repo.put("dist/run", "#!/usr/bin/env node\nthrow Error();");
    assert!(gaps().contains("bytes differ"));
    repo.put("dist/run", launcher);
    assert!(gaps().contains("missing launcher dependency"));
    repo.put("dist/dep.js", "export const x = 1;");
    assert!(!gaps().contains("missing launcher dependency"));
}
