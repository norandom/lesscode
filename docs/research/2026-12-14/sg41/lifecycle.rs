// Isolated SG41 experiment. Only the SG40 reply plan with an empty ledger.
use serde_json::{json, Value};
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::io::Write;
use std::os::unix::fs::PermissionsExt;
use std::path::Path;
use std::process::{Command, Stdio};

type Check<T> = Result<T, Box<dyn std::error::Error>>;
type Bundle = BTreeMap<String, Vec<u8>>;
const DIR: &str = ".kiro/specs/replies/";
const LEDGER: &str = ".kiro/steps/ledger.jsonl";
const OUTPUTS: [&str; 14] = [
    "base.ir.json",
    "step.ir.json",
    "evidence.json",
    "inputs.json",
    "observed.json",
    "predicted.json",
    "query.smt2",
    "receipt.json",
    "solver.out",
    "values.json",
    "baseline.jsonl",
    "tools.sha256",
    "manifest.json",
    "verdict.json",
];

fn require(condition: bool, why: &'static str) -> Check<()> {
    if !condition {
        return Err(why.into());
    }
    Ok(())
}

fn git(args: &[&str]) -> Check<Vec<u8>> {
    let output = Command::new("git").args(args).output()?;
    require(output.status.success(), "git")?;
    Ok(output.stdout)
}

fn revision(name: &str) -> Check<String> {
    Ok(String::from_utf8(git(&["rev-parse", "--verify", name])?)?
        .trim()
        .to_owned())
}

fn digest(data: &[u8]) -> Check<String> {
    let mut child = Command::new("sha256sum")
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()?;
    child.stdin.take().ok_or("stdin")?.write_all(data)?;
    let result = child.wait_with_output()?;
    require(result.status.success(), "sha256sum")?;
    Ok(std::str::from_utf8(&result.stdout)?
        .split_whitespace()
        .next()
        .ok_or("digest")?
        .to_owned())
}

fn selection(path: &str, plan: &str) -> Check<Value> {
    require(Path::new(path).is_file(), "no selection")?;
    let state: Value = serde_json::from_slice(&fs::read(path)?)?;
    require(
        state["manifest"].is_string() && state["verdict"].is_string(),
        "incomplete check",
    )?;
    require(state["plan"] == digest(&fs::read(plan)?)?, "plan")?;
    require(state["base"] == revision("main")?, "base")?;
    let id = state["revision"].as_str().ok_or("revision")?;
    let declaration = git(&["show", &format!("{id}:{DIR}step.json")])?;
    require(state["declaration"] == digest(&declaration)?, "declaration")?;
    Ok(state)
}

fn regular(path: &Path) -> Check<Vec<u8>> {
    let meta = fs::symlink_metadata(path)?;
    require(
        meta.is_file() && meta.permissions().mode() & 0o111 == 0,
        "output mode",
    )?;
    Ok(fs::read(path)?)
}

fn working() -> Check<Bundle> {
    let mut bundle = Bundle::new();
    for item in fs::read_dir(DIR)? {
        let file = item?;
        let name = file.file_name().into_string().map_err(|_| "path")?;
        if name != "step.json" {
            bundle.insert(name, regular(&file.path())?);
        }
    }
    let names: BTreeSet<_> = bundle.keys().map(String::as_str).collect();
    require(names == OUTPUTS.into_iter().collect(), "inventory")?;
    Ok(bundle)
}

fn line(value: &Value) -> Check<Vec<u8>> {
    let mut bytes = serde_json::to_vec(value)?;
    bytes.push(b'\n');
    Ok(bytes)
}

fn verified(bundle: &Bundle, state: &Value) -> Check<Value> {
    let raw = &bundle["verdict.json"];
    require(state["verdict"] == digest(raw)?, "verdict")?;
    let verdict: Value = serde_json::from_slice(raw)?;
    let mut identity = state.clone();
    identity
        .as_object_mut()
        .ok_or("selection")?
        .remove("verdict");
    require(verdict["binding"] == identity, "verdict binding")?;
    let manifest = &bundle["manifest.json"];
    require(state["manifest"] == digest(manifest)?, "manifest")?;
    identity
        .as_object_mut()
        .ok_or("selection")?
        .remove("manifest");
    for (name, data) in bundle {
        if name != "verdict.json" && name != "manifest.json" {
            identity["files"][name] = json!([data.len(), digest(data)?]);
        }
    }
    require(*manifest == line(&identity)?, "artifact bytes")?;
    require(
        verdict["result"] == "accepted"
            && verdict["revision"] == state["revision"]
            && verdict["base"] == state["base"],
        "decision",
    )?;
    Ok(verdict)
}

fn entry(verdict: &Value, state: &Value, date: &str) -> Check<Vec<u8>> {
    civil_date(date).ok_or("ledger format")?;
    let mut row = json!({"previous":"", "date":date, "verdict_sha256":state["verdict"]});
    for field in ["step", "base", "revision", "result", "hashes", "size"] {
        row[field] = verdict.get(field).ok_or("missing field")?.clone();
    }
    let mut functions = Vec::new();
    for f in verdict["functions"].as_array().ok_or("functions")? {
        functions.push(json!({"file":f["file"],"function":f["function"],
                              "before":f["before"],"after":f["after"]}));
    }
    row["functions"] = Value::Array(functions);
    line(&row)
}

fn civil_date(date: &str) -> Option<()> {
    let parts: Vec<_> = date.split('-').collect();
    let [year, month, day] = parts.as_slice() else {
        return None;
    };
    let y: u32 = year.parse().ok()?;
    let m: u32 = month.parse().ok()?;
    let d: u32 = day.parse().ok()?;
    let leap = y % 4 == 0 && (y % 100 != 0 || y % 400 == 0);
    let last = match m {
        2 if leap => 29,
        2 => 28,
        4 | 6 | 9 | 11 => 30,
        1..=12 => 31,
        _ => return None,
    };
    ((1..=9999).contains(&y) && (1..=last).contains(&d) && date == format!("{y:04}-{m:02}-{d:02}"))
        .then_some(())
}

fn validate_ledger(bytes: &[u8], verdict: &Value, state: &Value) -> Check<()> {
    let row: Value = serde_json::from_slice(bytes).map_err(|_| "ledger format")?;
    let date = row["date"].as_str().ok_or("ledger format")?;
    require(bytes == entry(verdict, state, date)?, "ledger content")
}

fn record(state: &Value, args: &[String]) -> Check<&'static str> {
    let candidate = revision("HEAD")?;
    require(state["revision"] == candidate, "candidate")?;
    let verdict = verified(&working()?, state)?;
    let path = Path::new(LEDGER);
    if path.try_exists()? {
        validate_ledger(&regular(path)?, &verdict, state)?;
        return Ok("unchanged");
    }
    let expected = entry(&verdict, state, &args[4])?;
    fs::create_dir_all(path.parent().ok_or("ledger path")?)?;
    require(revision("HEAD")? == candidate, "candidate")?;
    require(selection(&args[2], &args[3])? == *state, "superseded")?;
    fs::File::create_new(path)?.write_all(&expected)?;
    Ok("appended")
}

fn tree(commit: &str) -> Check<BTreeMap<String, String>> {
    let raw = String::from_utf8(git(&["ls-tree", "-rz", commit])?)?;
    let mut entries = BTreeMap::new();
    for item in raw.split_terminator('\0') {
        let (info, path) = item.split_once('\t').ok_or("entry")?;
        entries.insert(path.to_owned(), info.to_owned());
    }
    Ok(entries)
}

fn committed(commit: &str, candidate: &str) -> Check<Bundle> {
    let parents = git(&["show", "-s", "--format=%P", commit])?;
    require(parents == format!("{candidate}\n").as_bytes(), "parent")?;
    let before = tree(candidate)?;
    let after = tree(commit)?;
    let added: BTreeSet<_> = after
        .keys()
        .filter(|p| !before.contains_key(*p))
        .cloned()
        .collect();
    let mut expected: BTreeSet<_> = OUTPUTS.iter().map(|name| format!("{DIR}{name}")).collect();
    expected.insert(LEDGER.into());
    require(added == expected, "committed outputs")?;
    require(
        before.iter().all(|(k, v)| after.get(k) == Some(v)),
        "changed input",
    )?;
    let mut bundle = Bundle::new();
    for name in added {
        let oid = after[&name]
            .strip_prefix("100644 blob ")
            .ok_or("committed mode")?;
        let bytes = git(&["cat-file", "blob", oid])?;
        bundle.insert(name.strip_prefix(DIR).unwrap_or(&name).to_owned(), bytes);
    }
    Ok(bundle)
}

fn run(args: &[String]) -> Check<&'static str> {
    require(args.len() >= 5, "usage")?;
    let state = selection(&args[2], &args[3])?;
    if args[1] == "record" {
        return record(&state, args);
    }
    require(args[1] == "guard" && args.len() == 6, "usage")?;
    let mut bundle = committed(
        &revision(&args[5])?,
        state["revision"].as_str().ok_or("revision")?,
    )?;
    let ledger = bundle.remove(LEDGER).ok_or("ledger")?;
    let verdict = verified(&bundle, &state)?;
    validate_ledger(&ledger, &verdict, &state)?;
    Ok("accepted")
}

fn main() {
    match run(&std::env::args().collect::<Vec<_>>()) {
        Ok(status) => println!("{status}"),
        Err(reason) => {
            println!("refused {reason}");
            std::process::exit(1);
        }
    }
}
