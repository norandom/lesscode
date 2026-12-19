//! A reviewed step reserves one directory per attempt next to its declared
//! evidence file. The reader always derives names, never follows a manifest.
use super::{sha256_hex_bytes, Context, Review};
use crate::step::{declaration::inside, obligation};
use serde_json::Value;
use std::collections::BTreeMap;
use std::fs;
use std::io::{ErrorKind, Write};
use std::path::Path;

pub(in crate::step) type Files = BTreeMap<String, Vec<u8>>;

pub(super) fn root(c: &Context, run: &str) -> String {
    format!("{}.d/{run}", c.declaration.outputs.evidence)
}

fn overlaps(a: &str, b: &str) -> bool {
    Path::new(a).starts_with(b) || Path::new(b).starts_with(a)
}

pub(in crate::step) fn outputs(c: &Context) -> Result<(), String> {
    let review = Review::select(c)?.ok_or("missing required review")?;
    let mut reserved = obligation::roots(c, &review)?;
    reserved.extend([c.path.clone(), ".git".into()]);
    let o = &c.declaration.outputs;
    let bundles = format!("{}.d", o.evidence);
    for name in [&o.ledger, &o.evidence, &o.verdict, &bundles] {
        if !inside(name)
            || name.split('/').any(|p| p.is_empty() || p == ".")
            || reserved.iter().any(|p| overlaps(p, name))
            || name.ends_with("/step.json")
        {
            return Err(format!("invalid or overlapping publication output {name}"));
        }
        reserved.insert(name.clone());
    }
    Ok(())
}

// Check ancestors as well as the leaf, even for an output not yet created.
pub(in crate::step) fn plain(repo: &Path, name: &str) -> Result<bool, String> {
    let mut path = repo.to_owned();
    for component in Path::new(name).components() {
        path.push(component);
        let meta = match path.symlink_metadata() {
            Err(e) if e.kind() == ErrorKind::NotFound => return Ok(false),
            other => other.map_err(|e| format!("{name}: {e}"))?,
        };
        if meta.is_dir() {
            continue;
        }
        if !meta.is_file() || path != repo.join(name) {
            return Err(format!("not a regular output: {name}"));
        }
        #[cfg(unix)]
        {
            use std::os::unix::fs::MetadataExt;
            if meta.mode() & 0o111 != 0 || meta.nlink() != 1 {
                return Err(format!("wrong mode or linked output: {name}"));
            }
        }
        return Ok(true);
    }
    Err(format!("expected file: {name}"))
}

pub(in crate::step) fn disk(repo: &Path, name: &str) -> Result<Vec<u8>, String> {
    if !plain(repo, name)? {
        return Err(format!("missing evidence {name}"));
    }
    fs::read(repo.join(name)).map_err(|e| format!("{name}: {e}"))
}

pub(super) fn put(repo: &Path, name: &str, bytes: &[u8], fresh: bool) -> Result<(), String> {
    plain(repo, name)?;
    let path = repo.join(name);
    let fail = |e| format!("{name}: {e}");
    fs::create_dir_all(path.parent().unwrap()).map_err(fail)?;
    let mut file = fs::OpenOptions::new()
        .create_new(fresh)
        .create(true)
        .truncate(true)
        .write(true)
        .open(path)
        .map_err(fail)?;
    file.write_all(bytes)
        .and_then(|_| file.sync_all())
        .map_err(fail)
}

pub(super) const GENERATED: &[&str] = &[
    "base-run.json",
    "step-run.json",
    "equivalent.json",
    "planted.json",
    "exchange/calibration.json",
    "exchange/solution.json",
    "exchange/difference.smt2",
    "exchange/difference.command.json",
    "exchange/difference.txt",
    "exchange/difference-version.command.json",
    "exchange/difference-version.txt",
    "exchange/solver-version.command.json",
    "exchange/solver-version.txt",
];

pub(super) fn generated(run: &Path, hashes: &BTreeMap<String, String>) -> Result<Files, String> {
    let mut files = Files::new();
    for &path in GENERATED {
        let data = disk(run, path)?;
        if hashes.get(path) != Some(&sha256_hex_bytes(&data)) {
            return Err(format!("changed generated receipt: {path}"));
        }
        files.insert(path.into(), data);
    }
    Ok(files)
}

pub(super) fn json(bytes: &[u8]) -> Result<Value, String> {
    serde_json::from_slice(bytes).map_err(|e| e.to_string())
}

pub(super) fn planned(work: &Path, files: &mut Files, protected: bool) -> Result<(), String> {
    let submission = json(&disk(work, "submission.json")?)?;
    let path = Path::new(
        submission["path"]
            .as_str()
            .ok_or("missing submitted plan")?,
    );
    let plan = fs::read(path).map_err(|e| e.to_string())?;
    let faults = disk(work, "faults/plan-run.json")?;
    if submission["plan"] != sha256_hex_bytes(&plan)
        || submission["run"] != sha256_hex_bytes(&faults)
    {
        return Err("changed planning receipts".into());
    }
    files.insert("plan.json".into(), plan);
    files.insert("plan-run.json".into(), faults);
    for name in ["baseline.json", "obligation.json"] {
        files.insert(name.into(), disk(work, name)?);
    }
    if protected {
        files.insert("pin.json".into(), disk(work, "pin.json")?);
    }
    Ok(())
}

impl super::Verified {
    fn verdict(&self, c: &Context, bytes: &[u8]) -> Result<Value, String> {
        if sha256_hex_bytes(bytes) != self.verdict_sha256 {
            return Err("changed or stale verdict".into());
        }
        let v = json(bytes)?;
        if v["receipt"] != "step-verdict-v1"
            || v["result"] != super::ACCEPTED
            || v["base"] != c.revisions.base
            || v["revision"] != c.revisions.step
            || v["hashes"] != serde_json::json!(c.hashes_of(&c.step_tree))
            || v["comparison"]["publication"] != "verified"
            || v["comparison"]["manifest_sha256"] != self.manifest_sha256
        {
            return Err("not a verified verdict for this candidate".into());
        }
        Ok(v)
    }

    // Both readers supply bytes by the registered name. No file named
    // by an untrusted JSON document is opened, even to inspect its type.
    pub(in crate::step) fn validate(
        &self,
        c: &Context,
        mut read: impl FnMut(&str) -> Result<Vec<u8>, String>,
    ) -> Result<Value, String> {
        if crate::step::review_anchor::required() {
            return super::concrete::publication::validate(c, self, read);
        }
        let out = &c.declaration.outputs;
        let v = self.verdict(c, &read(&out.verdict)?)?;
        let report = &v["comparison"];
        let root = root(c, &self.expected.run);
        let doc = read(&format!("{root}/manifest.json"))?;
        if sha256_hex_bytes(&doc) != self.manifest_sha256 {
            return Err("changed or stale manifest".into());
        }
        let mut files = Files::new();
        let criteria = !c.declaration.criteria.is_empty();
        for name in super::manifest::names(!report["protection"].is_null(), criteria) {
            files.insert(name.into(), read(&format!("{root}/{name}"))?);
        }
        if criteria && read(&out.evidence)? != files["criteria.json"] {
            return Err("criterion evidence differs".into());
        }
        if super::manifest::document(c, &self.expected, report, &files)? != doc {
            return Err("manifest differs from required receipts".into());
        }
        Ok(v)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn only_complete_original_receipts_can_be_collected() {
        let dir = std::env::temp_dir().join(super::super::fresh_id());
        let mut hashes = BTreeMap::new();
        for &name in GENERATED {
            hashes.insert(name.into(), sha256_hex_bytes(name.as_bytes()));
            put(&dir, name, name.as_bytes(), true).unwrap();
        }
        let original = generated(&dir, &hashes).unwrap();
        assert_eq!(original.len(), GENERATED.len());
        for &name in GENERATED {
            let file = dir.join(name);
            fs::remove_file(&file).unwrap();
            assert!(generated(&dir, &hashes).is_err());
            put(&dir, name, b"another run", true).unwrap();
            assert!(generated(&dir, &hashes).is_err());
            assert!(put(&dir, name, name.as_bytes(), true).is_err());
            put(&dir, name, name.as_bytes(), false).unwrap();
        }
        assert_eq!(generated(&dir, &hashes).unwrap(), original);
        fs::remove_dir_all(dir).unwrap();
    }

    #[cfg(unix)]
    #[test]
    fn neither_linked_files_nor_redirected_parents_are_evidence() {
        use std::os::unix::fs::symlink;
        let dir = std::env::temp_dir().join(super::super::fresh_id());
        put(&dir, "real/a", b"data", true).unwrap();
        symlink("real", dir.join("redirect")).unwrap();
        symlink("real/a", dir.join("alias")).unwrap();
        for path in ["redirect/a", "alias", "real"] {
            assert!(disk(&dir, path).is_err());
            assert!(put(&dir, path, b"replacement", false).is_err());
        }
        assert_eq!(disk(&dir, "real/a").unwrap(), b"data");
        fs::hard_link(dir.join("real/a"), dir.join("other")).unwrap();
        assert!(disk(&dir, "other").is_err());
        fs::remove_dir_all(dir).unwrap();
    }
}
