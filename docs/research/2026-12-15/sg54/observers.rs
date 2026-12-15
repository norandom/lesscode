// One serial writer under the mounted trial. Source and binary hashes are separate.
const INPUTS: [&str; 7] = [
    "Cargo.toml",
    "Cargo.lock",
    "src/main.rs",
    "src/lib.rs",
    "src/request.rs",
    "src/error.rs",
    "src/repair.rs",
];

fn blob(revision: &str, path: &str) -> Result<Vec<u8>> {
    let object = format!("{revision}:{path}");
    let result = Command::new("git")
        .current_dir(REPO)
        .args(["cat-file", "blob", &object])
        .output()?;
    ensure(result.status.success(), "missing source")?;
    Ok(result.stdout)
}

fn sources(state: &Value) -> Result<BTreeMap<&'static str, [Vec<u8>; 2]>> {
    ensure(
        state["base"] == git("main")? && state["revision"] == git("HEAD")?,
        "revisions",
    )?;
    let mut inputs = BTreeMap::new();
    for path in INPUTS {
        let base = blob(state["base"].as_str().ok_or("base")?, path)?;
        let step = blob(state["revision"].as_str().ok_or("step")?, path)?;
        if path != "src/repair.rs" && base != step {
            return Err(format!("changed fixed input {path}").into());
        }
        if fs::read(path)? != step {
            return Err(format!("worker {path}").into());
        }
        inputs.insert(path, [base, step]);
    }
    Ok(inputs)
}

fn compile_arm(proof: &str, arm: &str) -> Result<String> {
    let target = format!("/trial/criterion-build/{arm}");
    let status = Command::new("timeout")
        .args([
            "180",
            "cargo",
            "build",
            "--locked",
            "--offline",
            "--target-dir",
            &target,
        ])
        .current_dir(format!("{proof}/{arm}"))
        .status()?;
    ensure(status.success(), "observer build")?;
    let binary = format!("{proof}/{arm}.exe");
    fs::copy(format!("{target}/debug/lesscode-model"), &binary)?;
    digest(&binary)
}

fn build_pair(id: &str) -> Result<()> {
    let mut state = load(ACTIVE)?;
    let inputs = sources(&state)?;
    let proof = format!("/trial/proofs/{id}");
    fs::create_dir(&proof)?;
    let mut record = json!({"id":state["id"], "base":state["base"], "revision":state["revision"],
        "plan":state["plan"], "attempt":state["attempt"], "sources":{}});
    for (index, arm) in ["base", "step"].iter().enumerate() {
        let dir = format!("{proof}/{arm}");
        fs::create_dir_all(format!("{dir}/src"))?;
        for (path, pair) in &inputs {
            let file = format!("{dir}/{path}");
            fs::write(&file, &pair[index])?;
            record["sources"][arm][*path] = json!(digest(&file)?);
        }
        record[format!("{arm}_binary")] = json!(compile_arm(&proof, arm)?);
    }
    let file = format!("{proof}/build.json");
    fs::write(&file, serde_json::to_vec_pretty(&record)?)?;
    ensure(state == load(ACTIVE)?, "superseded build")?;
    state["build"] = json!(digest(&file)?);
    publish(&state)
}

fn checked_pair(id: &str) -> Result<Value> {
    let proof = format!("/trial/proofs/{id}");
    let state = load(ACTIVE)?;
    let file = format!("{proof}/build.json");
    ensure(state["build"] == digest(&file)?, "build record")?;
    let record = load(&file)?;
    for key in ["id", "base", "revision", "attempt", "plan"] {
        ensure(record[key] == state[key], "stale build")?;
    }
    for arm in ["base", "step"] {
        for path in INPUTS {
            if record["sources"][arm][path] != digest(&format!("{proof}/{arm}/{path}"))? {
                return Err(format!("built source {arm} {path}").into());
            }
        }
        if record[format!("{arm}_binary")] != digest(&format!("{proof}/{arm}.exe"))? {
            return Err(format!("binary {arm}").into());
        }
    }
    Ok(record)
}

fn run_observer(arm: &str) -> Result<()> {
    let id = active_id()?;
    ensure(matches!(arm, "base" | "step"), "arm")?;
    checked_pair(&id)?;
    let status = Command::new(format!("/trial/proofs/{id}/{arm}.exe")).status()?;
    ensure(status.success(), "observer")
}

fn bind_receipt(id: &str) -> Result<()> {
    let record = checked_pair(id)?;
    let receipt = load(&format!("/trial/proofs/{id}/receipt.json"))?;
    for key in ["sources", "base_binary", "step_binary"] {
        ensure(record[key] == receipt[key], "build evidence")?;
    }
    Ok(())
}
