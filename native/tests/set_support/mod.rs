//! A scratch directory with the inputs of a set, and `step set` through the binary, for the
//! tests of `.kiro/specs/report-set`, group 6.
#![allow(dead_code)]

use serde_json::{json, Value};
use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;

pub const FIXTURES: &str = concat!(env!("CARGO_MANIFEST_DIR"), "/tests/fixtures/report_set");
/// The step file of the fixtures and the two receipts it names beside it.
pub const STEP_FILES: [&str; 3] = ["step-shared-frame.json", "sf-before.json", "sf-after.json"];

/// A new directory of its own for one test, with the inputs in `inputs` and nothing in `out`.
pub struct Scratch {
    root: PathBuf,
}

impl Scratch {
    pub fn new(name: &str) -> Scratch {
        let root = std::env::temp_dir().join(format!("lc-set-{name}-{}", std::process::id()));
        let _ = fs::remove_dir_all(&root);
        fs::create_dir_all(root.join("inputs")).unwrap();
        fs::create_dir_all(root.join("out")).unwrap();
        for file in STEP_FILES {
            fs::copy(
                Path::new(FIXTURES).join(file),
                root.join("inputs").join(file),
            )
            .unwrap();
        }
        let check = fs::read(Path::new(FIXTURES).join("check.html")).unwrap();
        for page in ["a.html", "b.html"] {
            fs::write(root.join("inputs").join(page), &check).unwrap();
        }
        Scratch { root }
    }

    pub fn input(&self, name: &str) -> PathBuf {
        self.root.join("inputs").join(name)
    }

    pub fn out(&self, name: &str) -> PathBuf {
        self.root.join("out").join(name)
    }

    pub fn write_input(&self, name: &str, text: &str) {
        fs::write(self.input(name), text).unwrap();
    }

    /// The notes file, with a label for each named page.
    pub fn notes(&self, pages: &[(&str, &str, &str)], more: Value) -> PathBuf {
        let labels: Vec<Value> = pages
            .iter()
            .map(|(about, project, title)| json!({"about": about, "project": project, "title": title}))
            .collect();
        let mut file = json!({"schema": 1, "kind": "lesscode notes", "labels": labels});
        file.as_object_mut()
            .unwrap()
            .extend(more.as_object().unwrap().clone());
        self.write_input("notes.json", &file.to_string());
        self.input("notes.json")
    }

    /// Every file of a directory with its bytes.
    pub fn files(&self, dir: &str) -> BTreeMap<String, Vec<u8>> {
        fs::read_dir(self.root.join(dir))
            .unwrap()
            .map(|e| e.unwrap())
            .map(|e| {
                (
                    e.file_name().to_string_lossy().into_owned(),
                    fs::read(e.path()).unwrap(),
                )
            })
            .collect()
    }

    pub fn names_in(&self, dir: &str) -> Vec<String> {
        self.files(dir).into_keys().collect()
    }

    /// `step set` with `args`, from the scratch directory: exit code, standard output and error.
    pub fn set(&self, args: &[&dyn AsRef<std::ffi::OsStr>]) -> (Option<i32>, String, String) {
        let output = Command::new(env!("CARGO_BIN_EXE_lesscode-core"))
            .arg("step")
            .arg("set")
            .args(args.iter().map(|a| a.as_ref()))
            .current_dir(&self.root)
            .output()
            .unwrap();
        let text = |bytes: Vec<u8>| String::from_utf8(bytes).unwrap();
        (
            output.status.code(),
            text(output.stdout),
            text(output.stderr),
        )
    }
}

impl Drop for Scratch {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.root);
    }
}
