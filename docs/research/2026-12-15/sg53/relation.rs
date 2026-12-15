// The SG38 observer takes one JSON event history per line.
use std::collections::BTreeMap;
use std::process::Stdio;

fn domain() -> Result<Vec<Vec<u8>>> {
    let plan = load(PLAN)?;
    let rule = &plan["domain"];
    let events = json!([
        "blue",
        "red",
        "cut off",
        "refused",
        "offline error",
        "blank",
        "other filter"
    ]);
    ensure(
        rule["events"] == events && rule["length"] == json!([1, 3]),
        "alphabet",
    )?;
    let mut histories = Vec::new();
    let mut level = vec![Vec::new()];
    for _ in 1..=3 {
        let mut next = Vec::new();
        for word in &level {
            for event in 0..7 {
                let mut longer = word.clone();
                longer.push(event);
                next.push(longer);
            }
        }
        histories.extend_from_slice(&next);
        level = next;
    }
    ensure(rule["cases"] == histories.len(), "plan count")?;
    Ok(histories)
}

fn observe_all(binary: &str, histories: &[Vec<u8>]) -> Result<Vec<Value>> {
    let mut child = Command::new("timeout")
        .args(["15", binary])
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()?;
    {
        let mut input = child.stdin.take().ok_or("stdin")?;
        for word in histories {
            serde_json::to_writer(&mut input, word)?;
            input.write_all(b"\n")?;
        }
    }
    let output = child.wait_with_output()?;
    ensure(output.status.success(), "observer exit")?;
    let records = std::str::from_utf8(&output.stdout)?
        .lines()
        .map(serde_json::from_str)
        .collect::<std::result::Result<Vec<Value>, _>>()?;
    ensure(records.len() == histories.len(), "observer count")?;
    Ok(records)
}

fn encode(base: &[Value], step: &[Value]) -> Result<(String, Vec<Value>)> {
    let mut table = Vec::new();
    let mut ids = BTreeMap::new();
    let mut lines = vec![
        "(set-logic QF_UFLIA)".into(),
        "(declare-const history Int)".into(),
        format!("(assert (and (<= 0 history) (< history {})))", base.len()),
    ];
    for (arm, records) in [("base", base), ("step", step)] {
        lines.push(format!("(declare-fun {arm} (Int) Int)"));
        for (index, record) in records.iter().enumerate() {
            let key = serde_json::to_string(record)?;
            let id = ids.entry(key).or_insert_with(|| {
                table.push(record.clone());
                table.len() - 1
            });
            lines.push(format!("(assert (= ({arm} {index}) {id}))"));
        }
    }
    lines.push("(assert (distinct (base history) (step history)))".into());
    lines.push("(check-sat)".into());
    Ok((lines.join("\n") + "\n", table))
}

fn streams(proof: &str, base: &[Value], step: &[Value]) -> Result<()> {
    for name in ["observed", "predicted"] {
        let stream = load(&format!("{proof}/{name}.json"))?;
        ensure(stream.as_object().map(|m| m.len()) == Some(2), "arms")?;
        for (arm, records) in [("base", base), ("step", step)] {
            if stream[arm].as_array().map(Vec::as_slice) != Some(records) {
                return Err(format!("{name} {arm}").into());
            }
        }
    }
    Ok(())
}

fn first_query(id: &str, bytes: &[u8]) -> Result<()> {
    let proof = format!("/trial/proofs/{id}");
    let histories = domain()?;
    let base = observe_all(&format!("{proof}/base.exe"), &histories)?;
    let step = observe_all(&format!("{proof}/step.exe"), &histories)?;
    let differences: Vec<_> = (0..histories.len())
        .filter(|&i| base[i] != step[i])
        .collect();
    eprintln!("concrete {id} {differences:?}");
    ensure(
        load(&format!("{proof}/inputs.json"))? == json!(histories),
        "histories",
    )?;
    streams(&proof, &base, &step)?;
    let (query, values) = encode(&base, &step)?;
    ensure(
        load(&format!("{proof}/values.json"))? == Value::Array(values.clone()),
        "values",
    )?;
    ensure(bytes == query.as_bytes(), "relation")?;
    let summary = json!({"attempt":id, "histories":histories.len(), "differences":differences,
        "values":values.len(), "base":digest(&format!("{proof}/base.exe"))?,
        "step":digest(&format!("{proof}/step.exe"))?});
    fs::write(
        format!("{proof}/relation.json"),
        serde_json::to_vec_pretty(&summary)?,
    )?;
    Ok(())
}

fn validated_input(id: &str, input: &str, call: usize) -> Result<Vec<u8>> {
    let bytes = fs::read(input)?;
    if call == 1 {
        first_query(id, &bytes)?;
    } else {
        let stem = format!("/trial/live/{id}/1");
        ensure(
            fs::read(format!("{stem}.out"))? == b"sat\n",
            "unexpected witness",
        )?;
        let mut expected = fs::read(format!("{stem}.smt2"))?;
        expected.extend_from_slice(b"(get-value (history))\n");
        ensure(bytes == expected, "witness request")?;
    }
    Ok(bytes)
}
