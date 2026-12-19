//! Read-only Python scope suggestions. Module lookup never changes inventory paths.
use super::{check_spelling, digest, matches_rule, reject_link, validate_path, ScopeError};
use crate::adapters::driver::registry::embedded;
use serde::Serialize;
use std::{collections::BTreeMap, fs, path::Path};

pub const LIMIT: usize = 100;
pub const SCHEMA: &str = "responsibility-discovery-v1";

#[derive(Serialize, Default)]
pub struct Inventory {
    pub roots: BTreeMap<String, String>,
    pub files: BTreeMap<String, File>,
    pub excluded: Vec<String>,
    pub references: BTreeMap<String, String>,
    pub pack_sha256: String,
}

#[derive(Serialize)]
pub struct File {
    pub role: String,
    pub module_path: String,
    pub sha256: String,
    #[serde(skip)]
    pub text: String,
}

fn error(e: impl std::fmt::Display) -> ScopeError {
    ScopeError(e.to_string())
}

fn checked(root: &Path, relative: &str) -> Result<(), ScopeError> {
    validate_path(relative, true)?;
    let mut path = root.to_path_buf();
    for part in relative.split('/') {
        path.push(part);
        reject_link(&path)?;
    }
    Ok(())
}

impl Inventory {
    pub fn read(
        root: &Path,
        sources: &[String],
        tests: &[String],
        references: &[String],
    ) -> Result<Self, ScopeError> {
        reject_link(root)?;
        if sources.is_empty() {
            return Err(error("a source root is required"));
        }
        let mut result = Self {
            pack_sha256: embedded("python").map_err(error)?.digest.clone(),
            ..Self::default()
        };
        let mut names = BTreeMap::new();
        for (role, roots) in [("source", sources), ("test", tests)] {
            for path in roots {
                checked(root, path)?;
                check_spelling(&mut names, path)?;
                if !root.join(path).is_dir()
                    || result
                        .roots
                        .keys()
                        .any(|r| matches_rule(r, path) || matches_rule(path, r))
                {
                    return Err(error(format!("invalid or overlapping root: {path}")));
                }
                result.roots.insert(path.clone(), role.into());
            }
        }
        result.scan(root, &mut names)?;
        for path in references {
            checked(root, path)?;
            check_spelling(&mut names, path)?;
            if !root.join(path).is_file() {
                return Err(error(format!("invalid reference: {path}")));
            }
            result.references.insert(
                path.clone(),
                digest(&fs::read(root.join(path)).map_err(error)?),
            );
        }
        result.excluded.sort();
        Ok(result)
    }

    fn scan(
        &mut self,
        root: &Path,
        names: &mut BTreeMap<String, String>,
    ) -> Result<(), ScopeError> {
        let mut modules = BTreeMap::new();
        for (base, role) in self.roots.clone() {
            let mut dirs = vec![base.clone()];
            while let Some(dir) = dirs.pop() {
                let mut entries = fs::read_dir(root.join(&dir))
                    .map_err(error)?
                    .map(|entry| entry.map(|e| e.file_name()))
                    .collect::<Result<Vec<_>, _>>()
                    .map_err(error)?;
                entries.sort();
                for entry in entries {
                    let name = entry.into_string().map_err(|_| error("non-UTF8 path"))?;
                    let path = if dir == "." {
                        name
                    } else {
                        format!("{dir}/{name}")
                    };
                    validate_path(&path, false)?;
                    check_spelling(names, &path)?;
                    let full = root.join(&path);
                    let meta = reject_link(&full)?;
                    if meta.is_dir() {
                        dirs.push(path);
                        continue;
                    }
                    if !meta.is_file() {
                        return Err(error(format!("not a regular file: {path}")));
                    }
                    if !path.ends_with(".py") {
                        self.excluded.push(path);
                        continue;
                    }
                    if self.files.len() == LIMIT {
                        return Err(error(format!(
                            "discovery truncated after {LIMIT} Python files at {path}"
                        )));
                    }
                    let module_path = if role == "source" && base != "." {
                        path[base.len() + 1..].to_string()
                    } else {
                        path.clone()
                    };
                    let key = module_path.trim_end_matches(".py");
                    let key = key.strip_suffix("/__init__").unwrap_or(key).to_lowercase();
                    if let Some(other) = modules.insert(key, path.clone()) {
                        return Err(error(format!("ambiguous module: {other}, {path}")));
                    }
                    let text =
                        fs::read_to_string(full).map_err(|e| error(format!("{path}: {e}")))?;
                    self.files.insert(
                        path,
                        File {
                            role: role.clone(),
                            module_path,
                            sha256: digest(text.as_bytes()),
                            text,
                        },
                    );
                }
            }
        }
        Ok(())
    }
    pub fn identity(&self, expected: Option<&str>) -> Result<String, ScopeError> {
        let id = digest(&serde_json::to_vec(&(SCHEMA, self)).map_err(error)?);
        if expected.is_some_and(|s| s != id) {
            return Err(error("stale discovery snapshot"));
        }
        Ok(id)
    }
}
pub mod edges;
pub mod imports;
pub mod index;
pub mod inventory;
pub(crate) mod leads;
pub mod review;
pub mod survey;
pub(crate) mod traversal;
