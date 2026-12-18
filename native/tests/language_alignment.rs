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

#[test]
fn discovery_and_measurement_share_the_source_population_in_all_five_languages() {
    let samples = [
        (
            "python",
            "py",
            "def target(x):\n    if x: return 1\n    return 0\n",
            "def wrapper(): return target(1)",
            "def test_entry(): wrapper()",
        ),
        (
            "js",
            "js",
            "export function target(x){if(x) return 1;return 0;}",
            "function wrapper(){return target(1);}",
            "function testEntry(){wrapper();}",
        ),
        (
            "typescript",
            "ts",
            "function target(x:number){if(x) return 1;return 0;}",
            "function wrapper(){return target(1);}",
            "function testEntry(){wrapper();}",
        ),
        (
            "rust",
            "rs",
            "fn target(x:bool)->i32 { if x {return 1;} 0 }",
            "fn wrapper(){target(true);}",
            "fn test_entry(){wrapper();}",
        ),
        (
            "java",
            "java",
            "class A {int target(boolean x){if(x) return 1;return 0;}}",
            "class B {void wrapper(){a.target(true);}}",
            "class Test {void check(){b.wrapper();}}",
        ),
    ];
    for (lang, ext, body, caller, test) in samples {
        let repo = Repo::new(lang);
        let seed = format!("src/a.{ext}");
        let other = format!("src/b.{ext}");
        let tests = format!("tests/check.{ext}");
        repo.put(
            "package.json",
            r#"{"type":"module","scripts":{"test":"touch ran"}}"#,
        );
        repo.put(&seed, body);
        repo.put(&other, caller);
        repo.put(&tests, test);
        let args = [
            "discover",
            "--reviewed",
            "--root",
            ".",
            "--source-root",
            "src",
            "--test-root",
            "tests",
            "--lang",
            lang,
            "--file",
            &seed,
            "--function",
            "target",
        ];
        let report = repo.ok(&args);
        assert_eq!(report, repo.ok(&args));
        assert_eq!(report["complete"], false);
        assert_eq!(
            report["source_files"],
            serde_json::json!([seed, other]),
            "{lang} {}",
            report["graph"]
        );
        assert_eq!(
            report["graph"]["indirect_tests"][0], tests,
            "{lang} {}",
            report["graph"]
        );
        assert!(report["test_gap"].is_null());
        let inventory = repo.inventory();
        assert_eq!(inventory["snapshot"], report["snapshot"]);
        let digest = report["scope_sha256"].as_str().unwrap();
        let mut measure = vec![
            "measure-scope",
            "--root",
            ".",
            "--lang",
            lang,
            "--expect-scope",
            digest,
            "--file",
            &seed,
        ];
        assert!(!repo.reviewed(&measure, &inventory).status.success());
        measure.extend(["--file", &other]);
        let result = repo.reviewed(&measure, &inventory);
        assert!(
            result.status.success(),
            "{}",
            String::from_utf8_lossy(&result.stderr)
        );
        let measured: Value = serde_json::from_slice(&result.stdout).unwrap();
        assert_eq!(measured["edges"], report["measurement"]["edges"]);
        assert!(!repo.0.join("ran").exists());
        let output = Repo::new(&format!("mutations-{lang}"));
        let mutated = repo.reviewed(
            &[
                "mutate",
                "--lang",
                lang,
                "--source",
                &seed,
                "--out-dir",
                output.0.to_str().unwrap(),
                "--limit",
                "3",
            ],
            &inventory,
        );
        assert!(
            mutated.status.success(),
            "{lang}: {}",
            String::from_utf8_lossy(&mutated.stderr)
        );
        let changes: Value = serde_json::from_slice(&mutated.stdout).unwrap();
        let records = changes["mutants"].as_array().unwrap();
        assert!(!records.is_empty());
        for mutant in records {
            let changed =
                fs::read_to_string(output.0.join(mutant["file"].as_str().unwrap())).unwrap();
            assert_ne!(changed, body);
            assert_eq!(
                lesscode_core::specimen_runner::sha256_hex_bytes(changed.as_bytes()),
                mutant["sha256"]
            );
            lesscode_core::adapters::driver::tree::parse_clean(
                &seed,
                &changed,
                report["language"].as_str().unwrap(),
            )
            .unwrap();
        }
        repo.put(&tests, "// changed");
        assert!(!repo.reviewed(&measure, &inventory).status.success());
    }
}

#[test]
fn reviewed_seed_needs_a_location_and_ambiguous_calls_retain_candidates() {
    let repo = Repo::new("duplicate");
    repo.put(
        "a.py",
        "def f(x): return x\ndef f(x): return x + 1\ndef caller(): return f(1)",
    );
    repo.put("test.py", "def check(): caller()");
    let mut args = vec![
        "discover",
        "--reviewed",
        "--root",
        ".",
        "--lang",
        "python",
        "--file",
        "a.py",
        "--function",
        "f",
    ];
    let result = repo.cli(&args);
    assert!(!result.status.success());
    assert!(String::from_utf8_lossy(&result.stderr).contains("ambiguous"));
    args.extend(["--line", "2"]);
    let report = repo.ok(&args);
    assert_eq!(report["seed"][1], 1);
    assert_eq!(
        report["graph"]["declarations"]["f"]
            .as_array()
            .unwrap()
            .len(),
        2
    );
    assert!(!report["graph"]["unresolved"].as_array().unwrap().is_empty());
}

#[test]
fn truncated_discovery_explains_why_it_has_no_reviewed_scope() {
    let repo = Repo::new("truncated");
    repo.put("a.py", "def f(): return 0");
    for i in 0..256 {
        repo.put(&format!("s{i:03}.py"), "# no calls");
    }
    let report = repo.ok(&[
        "discover",
        "--reviewed",
        "--root",
        ".",
        "--lang",
        "python",
        "--file",
        "a.py",
        "--function",
        "f",
    ]);
    assert_eq!(report["truncated"], true);
    assert_eq!(report["omissions"]["s255.py"], "file limit");
    assert!(report["scope_sha256"].is_null());
    assert!(report["test_gap"].as_str().unwrap().contains("a.py"));
}

#[test]
fn root_test_is_a_lead_even_with_an_unavailable_runner() {
    let repo = Repo::new("root-test");
    repo.put(
        "package.json",
        r#"{"type":"module","exports":"./index.js"}"#,
    );
    repo.put(
        "index.js",
        "export class Queue { enqueue(x) { this.item = x; } }",
    );
    repo.put("test.js", "import test from 'ava';\nimport { Queue } from './index.js';\ntest('add', () => new Queue().enqueue(1));");
    assert!(repo.inventory()["files"]["index.js"]["roles"]
        .as_array()
        .unwrap()
        .iter()
        .any(|r| r == "entry"));
    let report = repo.ok(&[
        "discover",
        "--reviewed",
        "--root",
        ".",
        "--lang",
        "js",
        "--file",
        "index.js",
        "--function",
        "enqueue",
    ]);
    assert_eq!(report["source_files"], serde_json::json!(["index.js"]));
    assert_eq!(
        report["graph"]["direct_tests"],
        serde_json::json!(["test.js"])
    );
    assert!(report["omissions"]["test.js"]
        .as_str()
        .unwrap()
        .contains("ava"));
    assert!(report["test_gap"].is_null());
}

#[test]
fn a_late_test_call_displaces_a_possible_read_without_hiding_truncation() {
    let repo = Repo::new("late");
    repo.put("a.py", "def target(): return 42");
    repo.put(
        "test.py",
        &format!(
            "def check():\n{}    target()\n",
            format!("    [{}]\n", "x,".repeat(41)).repeat(100)
        ),
    );
    let report = repo.ok(&[
        "discover",
        "--reviewed",
        "--root",
        ".",
        "--lang",
        "python",
        "--file",
        "a.py",
        "--function",
        "target",
    ]);
    assert_eq!(
        report["graph"]["direct_tests"],
        serde_json::json!(["test.py"])
    );
    assert_eq!(
        report["leads"]["test.py"]["possible_reads"]
            .as_array()
            .unwrap()
            .len(),
        4095
    );
    assert_eq!(report["truncated"], true);
    assert!(report["scope_sha256"].is_null());
}
