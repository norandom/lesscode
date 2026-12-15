// The serial check owns ACTIVE. Only the Rust adapter can issue the contract.
const SPEC: &str = "/trial/reply/.kiro/specs/replies";

fn load(path: &str) -> Result<Value> {
    Ok(serde_json::from_slice(&fs::read(path)?)?)
}

fn ensure(ok: bool, reason: &'static str) -> Result<()> {
    if !ok {
        return Err(reason.into());
    }
    Ok(())
}

fn begin_call(query: &str, number: usize) -> Result<Value> {
    let mut state = load(ACTIVE)?;
    let plan = load(PLAN)?;
    ensure(plan["solver_sha256"] == digest(SOLVER)?, "solver")?;
    ensure(state["exit"].is_null(), "native already returned")?;
    if state["calls"].is_null() {
        state["calls"] = json!([]);
    }
    let calls = state["calls"].as_array_mut().ok_or("calls")?;
    ensure(number == calls.len() + 1 && number <= 2, "call order")?;
    calls.push(
        json!({"input":digest(query)?, "solver":plan["solver_sha256"],
                      "timeout":10, "path":query}),
    );
    publish(&state)?;
    Ok(state)
}

fn end_call(mut state: Value, dir: &str, number: usize) -> Result<()> {
    ensure(state == load(ACTIVE)?, "superseded call")?;
    let call = &mut state["calls"][number - 1];
    for ext in ["out", "err", "status"] {
        call[ext] = json!(digest(&format!("{dir}/{number}.{ext}"))?);
    }
    publish(&state)
}

fn call_files(dir: &str, count: usize) -> Result<()> {
    let mut expected = std::collections::BTreeSet::new();
    for n in 1..=count {
        for ext in ["smt2", "out", "err", "status"] {
            expected.insert(format!("{n}.{ext}"));
        }
    }
    for entry in fs::read_dir(dir)? {
        let name = entry?.file_name().into_string().map_err(|_| "filename")?;
        if !matches!(
            name.as_str(),
            "attempt.json" | "selected.json" | "start.json"
        ) {
            ensure(expected.remove(&name), "extra call file")?;
        }
    }
    ensure(expected.is_empty(), "missing call file")
}

fn check_calls(state: &Value, dir: &str, count: usize) -> Result<()> {
    call_files(dir, count)?;
    let calls = state["calls"]
        .as_array()
        .map(Vec::as_slice)
        .unwrap_or_default();
    ensure(calls.len() == count, "call count")?;
    for (index, call) in calls.iter().enumerate() {
        let stem = format!("{dir}/{}", index + 1);
        ensure(
            call["input"] == digest(&format!("{stem}.smt2"))?,
            "changed input",
        )?;
        for ext in ["out", "err", "status"] {
            ensure(
                call[ext] == digest(&format!("{stem}.{ext}"))?,
                "changed result",
            )?;
        }
        ensure(
            fs::read_to_string(format!("{stem}.status"))? == "exit status: 0",
            "solver exit",
        )?;
        ensure(fs::read(format!("{stem}.err"))?.is_empty(), "solver stderr")?;
    }
    Ok(())
}

fn witness(dir: &str, proof: &str, replay: &Value) -> Result<()> {
    let first = fs::read_to_string(format!("{dir}/1.smt2"))?;
    let next = fs::read_to_string(format!("{dir}/2.smt2"))?;
    ensure(next == first + "(get-value (history))\n", "witness request")?;
    let index = replay["index"].as_u64().ok_or("missing replay")? as usize;
    let answer = fs::read_to_string(format!("{dir}/2.out"))?;
    ensure(
        answer == format!("sat\n((history {index}))\n"),
        "witness index",
    )?;
    let inputs = load(&format!("{proof}/inputs.json"))?;
    let observed = load(&format!("{proof}/observed.json"))?;
    ensure(
        inputs[index].is_array() && replay["word"] == inputs[index],
        "witness word",
    )?;
    for side in ["base", "step"] {
        ensure(
            observed[side][index].is_array() && replay[side] == observed[side][index],
            "replay mismatch",
        )?;
    }
    ensure(replay["base"] != replay["step"], "no difference")
}

fn identity(state: &Value, item: &Value) -> Result<()> {
    ensure(
        item["base"] == state["base"] && item["revision"] == state["revision"],
        "revision",
    )
}

fn checked_result(state: &Value, dir: &str, verdict: &Value, passed: bool) -> Result<()> {
    let proof = format!("/trial/proofs/{}", state["id"]);
    let evidence = load(&format!("{SPEC}/evidence.json"))?;
    identity(state, &evidence)?;
    let mut criterion = load(&format!("{REPO}/{DECLARATION}"))?["criteria"][0].clone();
    criterion["passed"] = json!(passed);
    criterion["exit_code"] = json!(i32::from(!passed));
    ensure(evidence["criteria"] == json!([criterion]), "criterion")?;
    ensure(evidence["hashes"] == verdict["hashes"], "command inputs")?;
    let receipt = load(&format!("{proof}/receipt.json"))?;
    identity(state, &receipt)?;
    ensure(receipt["passed"] == passed, "receipt")?;
    ensure(receipt["cases"] == load(PLAN)?["domain"]["cases"], "domain")?;
    let first = fs::read_to_string(format!("{dir}/1.out"))?;
    if passed {
        ensure(first == "unsat\n" && receipt["solver"] == "unsat", "UNSAT")?;
        ensure(
            receipt["differences"] == 0 && receipt["solver_witness"].is_null(),
            "difference",
        )?;
    } else {
        ensure(first == "sat\n" && receipt["solver"] == "sat", "SAT")?;
        witness(dir, &proof, &receipt["solver_witness"])?;
    }
    Ok(())
}

fn validate(state: &Value, dir: &str) -> Result<()> {
    ensure(
        state["attempt"] == digest(&format!("{dir}/attempt.json"))?,
        "attempt",
    )?;
    ensure(
        state["plan"] == digest(&format!("{dir}/selected.json"))?,
        "selection",
    )?;
    ensure(
        state["declaration"] == digest(&format!("{REPO}/{DECLARATION}"))?,
        "declaration",
    )?;
    let verdict = load(&format!("{SPEC}/verdict.json"))?;
    identity(state, &verdict)?;
    let last = verdict["checks"]
        .as_array()
        .and_then(|v| v.last())
        .ok_or("checks")?;
    let passed = verdict["result"] == "accepted";
    ensure(state["exit"] == i32::from(!passed), "native status")?;
    if last["name"] == "tests and fault runs" {
        ensure(!passed && last["result"] == "refused", "test refusal")?;
        ensure(
            last["detail"]
                .as_str()
                .unwrap_or("")
                .contains("exit Some(100)"),
            "test failure",
        )?;
        ensure(
            !Path::new(&format!("{SPEC}/evidence.json")).exists(),
            "unexpected evidence",
        )?;
        ensure(
            !Path::new(&format!("/trial/proofs/{}", state["id"])).exists(),
            "unexpected proof",
        )?;
        return check_calls(state, dir, 0);
    }
    ensure(last["name"] == "evidence for criteria", "stage")?;
    ensure(
        last["result"] == if passed { "pass" } else { "refused" },
        "decision",
    )?;
    check_calls(state, dir, if passed { 1 } else { 2 })?;
    checked_result(state, dir, &verdict, passed)
}

fn issue_contract(state: &Value) -> Result<()> {
    let names: Vec<_> = state["files"].as_object().ok_or("files")?.keys().collect();
    ensure(names.len() == 7, "inventory")?;
    let contract = json!({"pins":state,"base":state["base"],"candidate":state["revision"],
        "directory":".kiro/specs/replies","declaration":DECLARATION,
        "ledger":".kiro/steps/ledger.jsonl","files":names,"format":"Native"});
    let path = "/trial/out/contract.json";
    fs::write(path, serde_json::to_vec_pretty(&contract)?)?;
    fs::write("/trial/out/contract.sha256", digest(path)?)?;
    Ok(())
}

fn complete() -> Result<()> {
    let id = active_id()?;
    let state = load(ACTIVE)?;
    let dir = format!("/trial/live/{id}");
    validate(&state, &dir)?;
    let status = state["exit"].as_i64().ok_or("pending")? as i32;
    if !state["calls"].is_null() {
        for file in ["observed.json", "inputs.json"] {
            fs::copy(
                format!("/trial/proofs/{id}/{file}"),
                format!("{dir}/{file}"),
            )?;
        }
    }
    seal(state, status)
}

fn finish(start: Value, status: i32) -> Result<()> {
    let id = active_id()?;
    let mut state = load(ACTIVE)?;
    let mut original = state.clone();
    original.as_object_mut().ok_or("state")?.remove("calls");
    ensure(original == start, "superseded")?;
    state["exit"] = json!(status);
    publish(&state)?;
    let probe = Command::new("python3")
        .args(["-Bu", "/trial/before.py", &id])
        .status()?;
    ensure(probe.success(), "adverse control")?;
    complete()
}
