// SG40 research verifier. The input directory contains the unsealed attempt.
use serde_json::{json, Value};
use std::collections::HashMap;
use std::fmt::Write;
use std::fs;
use std::process::{Command, Stdio};

type Check<T> = Result<T, Box<dyn std::error::Error>>;

fn read(path: &str) -> Check<Value> {
    Ok(serde_json::from_slice(&fs::read(path)?)?)
}

fn histories() -> Vec<Vec<u32>> {
    let mut words = Vec::new();
    for length in 1..=3 {
        for index in 0..7u32.pow(length) {
            words.push((0..length).rev().map(|n| index / 7u32.pow(n) % 7).collect());
        }
    }
    words
}

fn execute(program: &str, input: &str) -> Check<Vec<u8>> {
    let result = Command::new("timeout")
        .args(["15", program])
        .stdin(Stdio::from(fs::File::open(input)?))
        .output()?;
    if !result.status.success() {
        return Err(format!("execution failed for {program}").into());
    }
    Ok(result.stdout)
}

fn concrete(words: &[Vec<u32>], observed: &Value) -> Check<()> {
    let lines = words
        .iter()
        .map(serde_json::to_string)
        .collect::<Result<Vec<_>, _>>()?;
    fs::write("cases", lines.join("\n") + "\n")?;
    for side in ["base", "step"] {
        let path = format!("/trial/rebuilt/{side}/target/debug/lesscode-model");
        let bytes = execute(&path, "cases")?;
        let rows = std::str::from_utf8(&bytes)?
            .lines()
            .map(serde_json::from_str::<Value>)
            .collect::<Result<Vec<_>, _>>()?;
        if rows.len() != words.len() {
            return Err("incomplete replay".into());
        }
        for (i, row) in rows.iter().enumerate() {
            if *row != observed[side][i] {
                return Err(format!("replay {side} history {i} {:?}", words[i]).into());
            }
        }
        if side == "base"
            && (bytes != execute(&path, "cases")? || bytes != fs::read("baseline.jsonl")?)
        {
            return Err("baseline repeat".into());
        }
    }
    Ok(())
}

fn reconstruct(records: &Value, count: usize) -> Check<String> {
    let mut ids = HashMap::new();
    let mut values = Vec::new();
    let mut query = format!("(set-logic QF_UFLIA)\n(declare-const history Int)\n(assert (and (<= 0 history) (< history {count})))\n");
    for side in ["base", "step"] {
        writeln!(query, "(declare-fun {side} (Int) Int)")?;
        let rows = records[side].as_array().ok_or("missing arm")?;
        if rows.len() != count {
            return Err("record count".into());
        }
        for (i, row) in rows.iter().enumerate() {
            let id = ids.entry(row.to_string()).or_insert_with(|| {
                values.push(row);
                values.len() - 1
            });
            writeln!(query, "(assert (= ({side} {i}) {id}))")?;
        }
    }
    if json!(values) != read("values.json")? {
        return Err("value table".into());
    }
    query.push_str("(assert (distinct (base history) (step history)))\n(check-sat)\n");
    Ok(query)
}

fn verify() -> Check<()> {
    let words = histories();
    if read("inputs.json")? != json!(words) {
        return Err("corpus".into());
    }
    let observed = read("observed.json")?;
    if observed != read("predicted.json")? || observed["base"] != observed["step"] {
        return Err("predictions".into());
    }
    let query = reconstruct(&observed, words.len())?;
    if query != fs::read_to_string("query.smt2")? {
        return Err("difference query".into());
    }
    concrete(&words, &observed)?;
    let result = Command::new("/trial/solver/usr/bin/z3")
        .args(["-T:10", "query.smt2"])
        .output()?;
    if !result.status.success()
        || result.stdout != b"unsat\n"
        || result.stdout != fs::read("solver.out")?
    {
        return Err("solver".into());
    }
    println!("399 histories, both rebuilt arms, repeated base, reconstructed query, UNSAT");
    Ok(())
}

fn main() {
    if let Err(reason) = verify() {
        eprintln!("{reason}");
        std::process::exit(1);
    }
}
