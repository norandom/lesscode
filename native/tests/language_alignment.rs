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
