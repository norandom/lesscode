//! SG13 only. A single registered branch, empty predecessor and pinned producer.
use super::{
    guard::Standing,
    record::RecordArgs,
    revisions::{blob, commit_object, entries, resolve},
};
use crate::specimen_runner::sha256_hex_bytes as sha;
use serde_json::{json, Value};
use std::{collections::BTreeMap, fs, io::Write, path::Path};

const LEDGER: &str = ".kiro/steps/ledger.jsonl";
const VERDICT: &str = ".kiro/specs/trial/verdict.json";
const MANIFEST: &str = ".kiro/specs/trial/proof/manifest.json";
const PLAN: &str = ".kiro/specs/trial/plan.json";
const DECL: &str = ".kiro/specs/trial/step.json";
const REASON: &str = "fixture exception";
type Files = BTreeMap<String, (String, String)>;

fn require(ok: bool, why: &str) -> Result<(), String> {
    if ok {
        Ok(())
    } else {
        Err(why.into())
    }
}
fn parse(b: &[u8]) -> Result<Value, String> {
    serde_json::from_slice(b).map_err(|e| e.to_string())
}
fn files(repo: &Path, id: &str) -> Result<Files, String> {
    Ok(entries(repo, id, "")?
        .into_iter()
        .map(|e| (e.path, (e.mode, e.hash)))
        .collect())
}
fn registration(repo: &Path) -> Result<(Value, Files), String> {
    let p = parse(
        &fs::read(std::env::var("SG13_POLICY").unwrap_or("/registration".into()))
            .map_err(|_| "missing registration")?,
    )?;
    let c = p["revision"].as_str().ok_or("missing C")?;
    require(
        p["branch"] == "step/trial" && p["step"] == "trial",
        "wrong registration",
    )?;
    let tree = files(repo, c)?;
    for (path, key) in [(PLAN, "plan_sha256"), (DECL, "declaration")] {
        let (mode, id) = tree.get(path).ok_or("missing input")?;
        require(
            mode == "100644" && p[key] == sha(&blob(repo, id)?),
            "untrusted plan or declaration",
        )?;
    }
    require(!tree.contains_key(LEDGER), "expected empty predecessor")?;
    Ok((p, tree))
}

fn entry(
    p: &Value,
    overridden: bool,
    mut get: impl FnMut(&str) -> Result<Vec<u8>, String>,
) -> Result<Value, String> {
    let mut row = json!({"previous":"","date":p["date"],"base":p["base"],"revision":p["revision"],"step":"trial","hashes":p["hashes"]});
    if overridden {
        require(p["override"] == REASON, "override disabled")?;
        row["result"] = json!("overridden");
        row["reason"] = json!(REASON);
        return Ok(row);
    }
    let bytes = get(VERDICT)?;
    let v = parse(&bytes)?;
    let m = get(MANIFEST)?;
    require(p["manifest"] == sha(&m), "unregistered manifest")?;
    let manifest = parse(&m)?;
    let binding = &v["smt"];
    require(
        v["result"] == "accepted"
            && v["step"] == "trial"
            && p["verdict"] == sha(&bytes)
            && binding["manifest"] == p["manifest"]
            && v["hashes"] == p["hashes"],
        "unregistered verdict",
    )?;
    for k in ["base", "revision", "attempt", "plan_sha256"] {
        require(
            p[k].is_string() && binding[k] == p[k] && manifest[k] == p[k],
            "attempt mismatch",
        )?;
    }
    let inventory = manifest["files"].as_object().ok_or("no inventory")?;
    require(
        p["paths"] == json!(inventory.keys().collect::<Vec<_>>()),
        "inventory mismatch",
    )?;
    for (path, meta) in inventory {
        let b = get(path)?;
        require(
            meta["bytes"] == b.len() && meta["sha256"] == sha(&b),
            &format!("artifact mismatch {path}"),
        )?;
    }
    for n in 0..6 {
        let path = format!(".kiro/specs/trial/proof/run{n}/result.json");
        let r = parse(&get(&path)?)?;
        require(
            r["attempt"] == p["attempt"]
                && r["cases"] == 4usize.pow(n)
                && r["target_sha256"]
                    == inventory[&format!(".kiro/specs/trial/proof/n{n}.json")]["sha256"],
            "foreign receipt",
        )?;
    }
    row["result"] = json!("accepted");
    row["verdict_sha256"] = json!(sha(&bytes));
    row["smt"] = binding.clone();
    row["functions"] = json!(super::record::rows(&v));
    row["size"] = v["size"].clone();
    Ok(row)
}
fn line(v: Value) -> Vec<u8> {
    format!("{v}\n").into_bytes()
}

pub fn guard(repo: &Path, tip: &str) -> Result<Standing, String> {
    let (p, before) = registration(repo)?;
    let c = p["revision"].as_str().unwrap();
    let commit = commit_object(repo, tip)?;
    let raw = String::from_utf8_lossy(&commit);
    let parents: Vec<_> = raw
        .lines()
        .take_while(|s| !s.is_empty())
        .filter_map(|s| s.strip_prefix("parent "))
        .collect();
    require(parents == [c], "wrong parents")?;
    let mut delta = files(repo, tip)?;
    for (path, item) in before {
        require(
            delta.remove(&path) == Some(item),
            &format!("changed input {path}"),
        )?;
    }
    let overridden = delta.len() == 1 && delta.contains_key(LEDGER);
    let mut get = |path: &str| {
        let (mode, id) = delta.get(path).ok_or_else(|| format!("missing {path}"))?;
        require(mode == "100644", &format!("wrong mode {path}"))?;
        blob(repo, id)
    };
    let row = entry(&p, overridden, &mut get)?;
    require(get(LEDGER)? == line(row), "ledger mismatch")?;
    require(
        overridden || delta.len() == p["paths"].as_array().ok_or("no paths")?.len() + 3,
        "unexpected output",
    )?;
    Ok(if overridden {
        Standing::Overridden(REASON.into())
    } else {
        Standing::Accepted
    })
}

pub fn record(args: &RecordArgs) -> Result<(), String> {
    let repo = &args.repo;
    let (p, _) = registration(repo)?;
    let current = || require(p["revision"] == resolve(repo, "HEAD")?, "candidate moved");
    current()?;
    if args.overridden {
        require(
            args.reason.as_deref() == Some(REASON),
            "override needs authorized reason",
        )?;
    }
    let bytes = line(entry(&p, args.overridden, |path| {
        let f = repo.join(path);
        require(
            f.symlink_metadata().is_ok_and(|m| m.is_file()),
            &format!("missing {path}"),
        )?;
        fs::read(f).map_err(|e| e.to_string())
    })?);
    let ledger = repo.join(LEDGER);
    if ledger.exists() {
        return require(
            fs::read(ledger).map_err(|e| e.to_string())? == bytes,
            "ledger conflict",
        );
    }
    if let Ok(dir) = std::env::var("SG13_BARRIER") {
        let d = Path::new(&dir);
        fs::write(d.join("ready"), "validated").map_err(|e| e.to_string())?;
        for _ in 0..500 {
            if d.join("resume").exists() {
                break;
            }
            std::thread::sleep(std::time::Duration::from_millis(20));
        }
        require(d.join("resume").exists(), "barrier timeout")?;
    }
    current()?;
    fs::create_dir_all(ledger.parent().unwrap()).map_err(|e| e.to_string())?;
    let mut out = fs::File::create_new(ledger).map_err(|_| "ledger predecessor changed")?;
    out.write_all(&bytes).map_err(|e| e.to_string())
}
