// Research invoker. The local coordinator supplies a trusted request and two commands.
use serde::Deserialize;
use serde_json::{json, Value};
use std::collections::{BTreeMap, BTreeSet};
use std::fs::{self, File};
use std::io::{Read, Write};
use std::path::Path;
use std::process::{Command, Stdio};

type Check<T> = Result<T, Box<dyn std::error::Error>>;
type Files = BTreeMap<String, Vec<u8>>;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Request {
    pins: Value,
    produce: Vec<String>,
    validate: Vec<String>,
    files: BTreeSet<String>,
    receipts: Vec<String>,
}

fn line(value: &Value) -> Check<Vec<u8>> {
    let mut bytes = serde_json::to_vec(value)?;
    bytes.push(b'\n');
    Ok(bytes)
}

fn digest(data: &[u8]) -> Check<String> {
    let mut child = Command::new("sha256sum")
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()?;
    child.stdin.take().ok_or("stdin")?.write_all(data)?;
    let result = child.wait_with_output()?;
    if !result.status.success() {
        return Err("sha256sum".into());
    }
    Ok(std::str::from_utf8(&result.stdout)?
        .split_whitespace()
        .next()
        .ok_or("digest")?
        .to_owned())
}

// Only the invoker writes selection.json. The lock covers both comparison and rename.
fn select(expected: Option<&[u8]>, next: &[u8]) -> Check<()> {
    let lock = File::options()
        .create(true)
        .append(true)
        .open("selection.lock")?;
    lock.lock()?;
    if let Some(start) = expected {
        if fs::read("selection.json")? != start {
            return Err("superseded".into());
        }
    }
    fs::write("selection.tmp", next)?;
    fs::rename("selection.tmp", "selection.json")?;
    Ok(())
}

fn begin(pins: &Value) -> Check<Value> {
    let mut bytes = [0; 16];
    File::open("/dev/urandom")?.read_exact(&mut bytes)?;
    let mut state = pins.clone();
    state["attempt"] = json!(format!("{:032x}", u128::from_be_bytes(bytes)));
    select(None, &line(&state)?)?;
    Ok(state)
}

fn command(argv: &[String], dest: &Path) -> Check<()> {
    let (program, args) = argv.split_first().ok_or("no command")?;
    let status = Command::new(program)
        .args(args)
        .arg(dest)
        .stdin(Stdio::null())
        .status()?;
    if !status.success() {
        return Err(format!("{program} exited {status}").into());
    }
    Ok(())
}

fn snapshot(path: &Path, names: &BTreeSet<String>) -> Check<Files> {
    let mut files = Files::new();
    for entry in fs::read_dir(path)? {
        let item = entry?;
        let name = item.file_name().into_string().map_err(|_| "name")?;
        if !names.contains(&name) || !item.file_type()?.is_file() {
            return Err("inventory".into());
        }
        files.insert(name, fs::read(item.path())?);
    }
    if files.len() != names.len() {
        return Err("inventory".into());
    }
    Ok(files)
}

fn stamp(raw: &[u8], key: &str, value: &Value) -> Check<Vec<u8>> {
    let mut obj: Value = serde_json::from_slice(raw)?;
    if obj
        .as_object_mut()
        .ok_or("object")?
        .insert(key.to_owned(), value.clone())
        .is_some()
    {
        return Err("already bound".into());
    }
    line(&obj)
}

fn seal(request: &Request, state: &Value, mut files: Files) -> Check<(Files, Value)> {
    let native = files.remove("verdict.json").ok_or("verdict")?;
    let verdict: Value = serde_json::from_slice(&native)?;
    if verdict["result"] != "accepted"
        || verdict["base"] != state["base"]
        || verdict["revision"] != state["revision"]
    {
        return Err("decision".into());
    }
    for name in &request.receipts {
        let raw = files.get_mut(name).ok_or("receipt")?;
        *raw = stamp(raw, "attempt", &state["attempt"])?;
    }
    let mut manifest = state.clone();
    for (name, bytes) in &files {
        manifest["files"][name] = json!([bytes.len(), digest(bytes)?]);
    }
    let manifest = line(&manifest)?;
    let mut binding = state.clone();
    binding["manifest"] = json!(digest(&manifest)?);
    let verdict = stamp(&native, "binding", &binding)?;
    binding["verdict"] = json!(digest(&verdict)?);
    files.insert("manifest.json".into(), manifest);
    files.insert("verdict.json".into(), verdict);
    Ok((files, binding))
}

fn pause(dest: &Path, stage: &str, mode: &str) -> Check<()> {
    if mode == stage {
        fs::write(dest.join("paused"), stage)?;
        let mut signal = String::new();
        std::io::stdin().read_line(&mut signal)?;
        if signal != "resume\n" {
            return Err("interrupted".into());
        }
    }
    Ok(())
}

fn run(dest: &Path, mode: &str) -> Check<()> {
    let request: Request = serde_json::from_slice(&fs::read("request.json")?)?;
    fs::create_dir(dest)?;
    let state = begin(&request.pins)?;
    let start = line(&state)?;
    fs::write(dest.join("start.json"), &start)?;
    pause(dest, "begin", mode)?;
    command(&request.produce, dest)?;
    let raw = dest.join("raw");
    let files = snapshot(&raw, &request.files)?;
    command(&request.validate, dest)?;
    if files != snapshot(&raw, &request.files)? {
        return Err("changed during validation".into());
    }
    pause(dest, "validated", mode)?;
    let (bundle, binding) = seal(&request, &state, files)?;
    let path = dest.join("bundle");
    fs::create_dir(&path)?;
    for (name, bytes) in bundle {
        fs::write(path.join(name), bytes)?;
    }
    let end = line(&binding)?;
    select(Some(&start), &end)?;
    fs::write(dest.join("end.json"), end)?;
    Ok(())
}

fn main() {
    let args: Vec<_> = std::env::args().collect();
    if let Err(reason) = run(
        Path::new(&args[1]),
        args.get(2).map(String::as_str).unwrap_or(""),
    ) {
        eprintln!("unpublished: {reason}");
        std::process::exit(1);
    }
}
