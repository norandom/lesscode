//! Validate an explicit review independently of the measurement root.
use super::{read, Inventory};
use crate::adapters::capabilities::normalize_lang;
use std::path::{Path, PathBuf};

#[derive(clap::Args, Debug, Clone)]
pub struct Review {
    /// Root used by inventory. Required for JavaScript and reviewed scopes.
    #[arg(long, requires = "expect_snapshot")]
    pub review_root: Option<PathBuf>,
    /// Exact component inventory snapshot, including parent manifests.
    #[arg(long, requires = "review_root")]
    pub expect_snapshot: Option<String>,
}

impl Review {
    pub fn check(&self, lang: &str, paths: &[&Path]) -> Result<&'static str, String> {
        let name = normalize_lang(lang)?;
        match (&self.review_root, &self.expect_snapshot) {
            (Some(root), Some(expected)) => {
                let inventory = read(root, Some(expected))?;
                for path in paths {
                    let relative = inventory.relative(path)?;
                    inventory.select(&relative, name)?;
                }
            }
            (None, None) if name != "javascript" => (),
            _ => {
                return Err(format!(
                    "{name}: supply --review-root and --expect-snapshot from inventory"
                ))
            }
        }
        Ok(name)
    }

    pub fn scope(&self, lang: &str, root: &Path, files: &[String]) -> Result<&'static str, String> {
        let paths: Vec<_> = files.iter().map(|name| root.join(name)).collect();
        self.check(lang, &paths.iter().map(|p| p.as_path()).collect::<Vec<_>>())
    }
}

impl Inventory {
    pub fn relative(&self, source: &Path) -> Result<String, String> {
        let full = source
            .canonicalize()
            .map_err(|e| format!("{}: {e}", source.display()))?;
        let relative = full
            .strip_prefix(&self.root)
            .map_err(|_| format!("{} outside reviewed repository", source.display()))?;
        Ok(relative.to_str().ok_or("non-UTF8 file")?.replace('\\', "/"))
    }
}
