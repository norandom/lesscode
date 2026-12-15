// Included in the SG49 adapter. One trusted writer in the disposable mount.
use std::fs;
use std::io::Write;
use std::path::Path;

const ACTIVE: &str = "/trial/live/active.json";

fn publish(state: &Value) -> Result<()> {
    let tmp = "/trial/live/next";
    fs::write(tmp, serde_json::to_vec_pretty(state)?)?;
    Ok(fs::rename(tmp, ACTIVE)?)
}

fn begin(work: &str) -> Result<Value> {
    let prior: Value = if Path::new(ACTIVE).exists() {
        serde_json::from_slice(&fs::read(ACTIVE)?)?
    } else {
        json!({"id":0, "captures":{}})
    };
    let id = prior["id"].as_u64().ok_or("attempt")? + 1;
    let dir = format!("/trial/live/{id}");
    fs::create_dir(&dir)?;
    let case = work.strip_prefix("/trial/check-").ok_or("work")?;
    let link = format!("/trial/results/{case}/attempt.json");
    let mut attempt: Value = serde_json::from_slice(&fs::read(&link)?)?;
    if attempt["revision"] != git("HEAD")?
        || attempt["plan"] != digest(PLAN)?
        || attempt["previous"] != prior["revision"]
        || attempt["base"] != git("main")?
    {
        return Err("attempt inputs".into());
    }
    attempt["id"] = json!(id);
    fs::write(&link, serde_json::to_vec_pretty(&attempt)?)?;
    fs::copy(link, format!("{dir}/attempt.json"))?;
    fs::copy(PLAN, format!("{dir}/selected.json"))?;
    let pending = json!({"id":id, "base":attempt["base"], "revision":attempt["revision"],
        "plan":attempt["plan"], "declaration":digest(&format!("{REPO}/{DECLARATION}"))?,
        "captures":prior["captures"], "attempt":digest(&format!("{dir}/attempt.json"))?});
    fs::write(
        format!("{dir}/start.json"),
        serde_json::to_vec_pretty(&pending)?,
    )?;
    publish(&pending)?;
    Ok(pending)
}

fn active_id() -> Result<String> {
    let state: Value = serde_json::from_slice(&fs::read(ACTIVE)?)?;
    if state["revision"] != git("HEAD")?
        || state["plan"] != digest(PLAN)?
        || !state["files"].is_null()
    {
        return Err("inactive check".into());
    }
    Ok(state["id"].as_u64().ok_or("id")?.to_string())
}

fn solve(args: &[String]) -> Result<()> {
    let id = active_id()?;
    let input = format!("/trial/proofs/{id}/query.smt2");
    if std::env::var("SG51")? != id || args != ["-T:10", &input] {
        return Err("invocation".into());
    }
    let dir = format!("/trial/live/{id}");
    let call = if Path::new(&format!("{dir}/1.out")).exists() {
        2
    } else {
        1
    };
    let query = format!("{dir}/{call}.smt2");
    fs::File::create_new(&query)?.write_all(&fs::read(input)?)?;
    let output = Command::new(SOLVER).args(["-T:10", &query]).output()?;
    fs::write(format!("{dir}/{call}.out"), &output.stdout)?;
    fs::write(format!("{dir}/{call}.err"), &output.stderr)?;
    fs::write(format!("{dir}/{call}.status"), output.status.to_string())?;
    std::io::stdout().write_all(&output.stdout)?;
    std::io::stderr().write_all(&output.stderr)?;
    std::process::exit(output.status.code().unwrap_or(1))
}

fn collect(dir: &str, proof: &str) -> Result<Vec<&'static str>> {
    let mut names = vec!["attempt.json", "selected.json", "verdict.json"];
    let source = format!("{REPO}/.kiro/specs/replies");
    fs::copy(
        format!("{source}/verdict.json"),
        format!("{dir}/verdict.json"),
    )?;
    if Path::new(proof).exists() {
        fs::copy(
            format!("{source}/evidence.json"),
            format!("{dir}/evidence.json"),
        )?;
        names.push("evidence.json");
        for name in ["query.smt2", "solver.out", "receipt.json"] {
            fs::copy(format!("{proof}/{name}"), format!("{dir}/{name}"))?;
            names.push(name);
        }
        let call = if Path::new(&format!("{dir}/2.out")).exists() {
            2
        } else {
            1
        };
        for (file, ext) in [("query.smt2", "smt2"), ("solver.out", "out")] {
            if fs::read(format!("{dir}/{file}"))? != fs::read(format!("{dir}/{call}.{ext}"))? {
                return Err("solver output mismatch".into());
            }
        }
    }
    Ok(names)
}

fn finish(mut state: Value, status: i32) -> Result<()> {
    let id = active_id()?;
    if serde_json::from_slice::<Value>(&fs::read(ACTIVE)?)? != state {
        return Err("superseded".into());
    }
    let dir = format!("/trial/live/{id}");
    let names = collect(&dir, &format!("/trial/proofs/{id}"))?;
    for entry in fs::read_dir(&dir)? {
        let path = entry?.path();
        let name = path.to_str().ok_or("capture path")?;
        state["captures"][name] = json!(digest(name)?);
    }
    for name in names {
        state["files"][name] = state["captures"][format!("{dir}/{name}")].clone();
    }
    state["verdict"] = state["files"]["verdict.json"].clone();
    state["exit"] = json!(status);
    fs::write(
        format!("{dir}/end.json"),
        serde_json::to_vec_pretty(&state)?,
    )?;
    publish(&state)
}
