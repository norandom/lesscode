//! Shared read-only inventory path rules.
use super::{fs, BTreeMap, Path, ScopeError};
pub(super) fn validate_path(path: &str, allow_root: bool) -> Result<(), ScopeError> {
    if (allow_root && path == ".")
        || (!path.is_empty()
            && !path.contains(['\\', ':', '\0'])
            && path.split('/').all(|part| {
                !part.is_empty() && part != "." && part != ".." && !part.ends_with(['.', ' '])
            }))
    {
        Ok(())
    } else {
        Err(ScopeError(format!(
            "invalid normalized relative path: {path}"
        )))
    }
}
pub(super) fn check_spelling(
    spellings: &mut BTreeMap<String, String>,
    path: &str,
) -> Result<(), ScopeError> {
    // Prefixes also collide: `Src/a.py` and `src/b.py` are not portable.
    let mut prefix = String::new();
    for part in path.split('/') {
        if !prefix.is_empty() {
            prefix.push('/');
        }
        prefix.push_str(part);
        if let Some(prior) = spellings.insert(prefix.to_lowercase(), prefix.clone()) {
            if prior != prefix {
                return Err(ScopeError(format!(
                    "case-colliding paths: {prior}, {prefix}"
                )));
            }
        }
    }
    Ok(())
}
pub(super) fn reject_link(path: &Path) -> Result<fs::Metadata, ScopeError> {
    let metadata =
        fs::symlink_metadata(path).map_err(|e| ScopeError(format!("{}: {e}", path.display())))?;
    #[cfg(windows)]
    let reparse = {
        use std::os::windows::fs::MetadataExt;
        metadata.file_attributes() & 0x400 != 0
    };
    #[cfg(not(windows))]
    let reparse = false;
    if metadata.file_type().is_symlink() || reparse {
        return Err(ScopeError(format!(
            "symlink/reparse point is forbidden: {}",
            path.display()
        )));
    }
    Ok(metadata)
}
