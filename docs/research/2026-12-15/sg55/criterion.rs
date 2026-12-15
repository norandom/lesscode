// The harness can pause a serial trial at three boundaries. It never supplies a decision.
fn boundary(id: &str, stage: &str) -> Result<()> {
    if !Path::new("/trial/gates").exists() {
        return Ok(());
    }
    let stem = format!("/trial/gates/{id}-{stage}");
    fs::write(
        format!("{stem}.tmp"),
        std::env::current_dir()?.as_os_str().as_encoded_bytes(),
    )?;
    fs::rename(format!("{stem}.tmp"), format!("{stem}.ready"))?;
    let start = std::time::Instant::now();
    while !Path::new(&format!("{stem}.done")).exists() {
        ensure(
            !Path::new(&format!("{stem}.failed")).exists(),
            "control failure",
        )?;
        ensure(start.elapsed().as_secs() < 300, "control timeout")?;
        std::thread::sleep(std::time::Duration::from_millis(20));
    }
    Ok(())
}

fn save_json(dir: &str, name: &str, value: &impl serde::Serialize) -> Result<()> {
    Ok(fs::write(
        format!("{dir}/{name}.json"),
        serde_json::to_vec(value)?,
    )?)
}

fn run_pair(id: &str, histories: &[Vec<u8>]) -> Result<[Vec<Value>; 2]> {
    checked_pair(id)?;
    let dir = format!("/trial/proofs/{id}");
    Ok([
        observe_all(&format!("{dir}/base.exe"), histories)?,
        observe_all(&format!("{dir}/step.exe"), histories)?,
    ])
}

fn replay_one(id: &str, histories: &[Vec<u8>], index: usize) -> Result<Value> {
    let word = histories.get(index).ok_or("witness domain")?;
    let [base, step] = run_pair(id, std::slice::from_ref(word))?;
    ensure(base != step, "witness did not reproduce")?;
    Ok(json!({"index":index,"word":word,"base":base[0],"step":step[0]}))
}

fn invoke_z3(id: &str, query: &str, first: bool) -> Result<String> {
    let dir = format!("/trial/proofs/{id}");
    let path = format!("{dir}/query.smt2");
    fs::write(&path, query)?;
    if first {
        boundary(id, "input")?;
    }
    let result = Command::new("timeout")
        .args(["13", "/trial/bind", "solve", "-T:10", &path])
        .env("SG51", id)
        .output()?;
    ensure(result.status.success(), "solver invocation")?;
    fs::write(format!("{dir}/solver.out"), &result.stdout)?;
    Ok(String::from_utf8(result.stdout)?.trim().to_owned())
}

fn compare_models(id: &str, histories: &[Vec<u8>], actual: &[Vec<Value>; 2]) -> Result<String> {
    let dir = format!("/trial/proofs/{id}");
    let (a, base) = predictions(&format!("{dir}/base/src/repair.rs"), histories)?;
    let (b, step) = predictions(&format!("{dir}/step/src/repair.rs"), histories)?;
    save_json(&dir, "base.ir", &a)?;
    save_json(&dir, "step.ir", &b)?;
    save_json(&dir, "predicted", &json!({"base":base,"step":step}))?;
    ensure(base == actual[0], "base prediction")?;
    ensure(step == actual[1], "step prediction")?;
    let (query, values) = encode(&base, &step)?;
    save_json(&dir, "values", &values)?;
    Ok(query)
}

fn criterion(id: &str) -> Result<()> {
    let dir = format!("/trial/proofs/{id}");
    let histories = domain()?;
    let mut receipt = checked_pair(id)?;
    let actual = run_pair(id, &histories)?;
    save_json(&dir, "inputs", &histories)?;
    save_json(
        &dir,
        "observed",
        &json!({"base":actual[0],"step":actual[1]}),
    )?;
    ensure(
        observe_all(&format!("{dir}/base.exe"), &histories)? == actual[0],
        "unstable base",
    )?;
    let different: Vec<_> = (0..histories.len())
        .filter(|&i| actual[0][i] != actual[1][i])
        .collect();
    receipt["cases"] = json!(histories.len());
    receipt["differences"] = json!(different.len());
    receipt["initial_differences"] = json!(different
        .iter()
        .filter(|&&i| histories[i].iter().all(|&x| x < 5))
        .count());
    if let Some(&first) = different.first() {
        receipt["minimal"] = replay_one(id, &histories, first)?;
    }
    let query = compare_models(id, &histories, &actual)?;
    receipt["prediction_errors"] = json!({"base":0,"step":0});
    let answer = invoke_z3(id, &query, true)?;
    receipt["solver"] = json!(answer);
    match answer.as_str() {
        "sat" => {
            let text = invoke_z3(id, &(query + "(get-value (history))\n"), false)?;
            let index = text
                .strip_prefix("sat\n((history ")
                .and_then(|s| s.strip_suffix("))"))
                .ok_or("no witness")?
                .parse::<usize>()?;
            receipt["solver_witness"] = replay_one(id, &histories, index)?;
        }
        "unsat" => ensure(different.is_empty(), "concrete mismatch")?,
        _ => return Err("solver incomplete".into()),
    }
    let passed = answer == "unsat" && different.is_empty();
    receipt["passed"] = json!(passed);
    save_json(&dir, "receipt", &receipt)?;
    std::process::exit(i32::from(!passed))
}
