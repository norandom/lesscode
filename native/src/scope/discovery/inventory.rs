//! Stable repository evidence. The root is the authorized boundary, never the seed's directory.
use super::{check_spelling, digest, reject_link, validate_path};
use crate::adapters::capabilities::{registry, Capability};
use serde::Serialize;
use std::{collections::BTreeMap, fs, path::Path};

mod component;
mod modules;
pub mod route;
pub(crate) fn committed(
    input: &BTreeMap<String, Vec<u8>>,
) -> Result<BTreeMap<String, Component>, String> {
    if input.len() > MAX_ENTRIES || input.values().map(Vec::len).sum::<usize>() > MAX_BYTES as usize
    {
        return Err("scope budget".into());
    }
    let mut files = component::describe(input, &registry());
    modules::collect(&mut files);
    Ok(files)
}
pub mod selection;
pub use component::Component;
pub(crate) const MAX_ENTRIES: usize = 16384;
pub(crate) const MAX_BYTES: u64 = 128 * 1024 * 1024;
const MAX_DEPTH: usize = 48;

#[derive(Serialize)]
pub struct Inventory {
    pub receipt: &'static str,
    pub root: String,
    pub capabilities: Vec<Capability>,
    pub files: BTreeMap<String, Component>,
    pub exclusions: BTreeMap<String, &'static str>,
    pub limits: Limits,
    pub snapshot: String,
}

#[derive(Serialize)]
pub struct Limits {
    entries: usize,
    bytes: u64,
    depth: usize,
}

#[derive(Default)]
struct Scan {
    files: BTreeMap<String, Vec<u8>>,
    excluded: BTreeMap<String, &'static str>,
    paths: BTreeMap<String, String>,
    remaining: u64,
    seen: usize,
}

fn message(err: impl std::fmt::Display) -> String {
    err.to_string()
}

impl Scan {
    fn visit(&mut self, root: &Path, dir: &str, depth: usize) -> Result<(), String> {
        if depth > MAX_DEPTH {
            return Err(format!("inventory depth limit {MAX_DEPTH} at {dir}"));
        }
        let mut names = Vec::new();
        for entry in fs::read_dir(root.join(dir)).map_err(message)? {
            self.seen += 1;
            if self.seen > MAX_ENTRIES {
                return Err(format!("inventory limit {MAX_ENTRIES} entries at {dir}"));
            }
            let name = entry
                .map_err(message)?
                .file_name()
                .into_string()
                .map_err(|_| format!("non-UTF8 path in {dir}"))?;
            names.push(name);
        }
        names.sort();
        for name in names {
            let path = if dir.is_empty() {
                name.clone()
            } else {
                format!("{dir}/{name}")
            };
            validate_path(&path, false).map_err(message)?;
            check_spelling(&mut self.paths, &path).map_err(message)?;
            let full = root.join(&path);
            let meta = reject_link(&full).map_err(message)?;
            if meta.is_dir() {
                if matches!(
                    name.as_str(),
                    ".git" | "node_modules" | ".venv" | "__pycache__" | "target"
                ) {
                    self.excluded
                        .insert(path, "version control, dependencies or build cache");
                } else {
                    self.visit(root, &path, depth + 1)?;
                }
            } else if meta.is_file() {
                self.add(full.as_path(), path, meta.len())?;
            } else {
                return Err(format!("not a regular file: {path}"));
            }
        }
        Ok(())
    }

    fn add(&mut self, full: &Path, path: String, len: u64) -> Result<(), String> {
        use std::io::Read;
        let error = || format!("inventory byte limit {MAX_BYTES} at {path}");
        if len > self.remaining {
            return Err(error());
        }
        let mut bytes = Vec::new();
        fs::File::open(full)
            .map_err(message)?
            .take(self.remaining + 1)
            .read_to_end(&mut bytes)
            .map_err(message)?;
        self.remaining = self
            .remaining
            .checked_sub(bytes.len() as u64)
            .ok_or_else(error)?;
        self.files.insert(path, bytes);
        Ok(())
    }
}

pub fn read(root: &Path, expected: Option<&str>) -> Result<Inventory, String> {
    if !reject_link(root).map_err(message)?.is_dir() {
        return Err("expected a repository directory".into());
    }
    let mut scan = Scan {
        remaining: MAX_BYTES,
        ..Default::default()
    };
    scan.visit(root, "", 0)?;
    let capabilities = registry();
    let mut files = component::describe(&scan.files, &capabilities);
    modules::collect(&mut files);
    let mut result = Inventory {
        receipt: "component-inventory-v1",
        root: root
            .canonicalize()
            .map_err(message)?
            .to_str()
            .ok_or("non-UTF8 repository path")?
            .to_owned(),
        files,
        capabilities,
        exclusions: scan.excluded,
        limits: Limits {
            entries: MAX_ENTRIES,
            bytes: MAX_BYTES,
            depth: MAX_DEPTH,
        },
        snapshot: String::new(),
    };
    result.snapshot = digest(&serde_json::to_vec(&result).map_err(message)?);
    if expected.is_some_and(|s| s != result.snapshot) {
        return Err("stale inventory snapshot, review the repository again".into());
    }
    Ok(result)
}

impl Inventory {
    pub fn select(&self, path: &str, lang: &str) -> Result<&Component, String> {
        let file = self
            .files
            .get(path)
            .ok_or_else(|| format!("{path} outside reviewed inventory"))?;
        if file.language != Some(lang) {
            return Err(format!(
                "{path}: requested {lang}, found {:?} ({})",
                file.language, file.dialect
            ));
        }
        if let Some(reason) = &file.conflict {
            return Err(format!("{path}: {reason}"));
        }
        Ok(file)
    }
}
