use crate::lower::Model;
use serde_json::{json, Value};

pub fn cases() -> Vec<Vec<u32>> {
    let mut inputs = vec![];
    for t in (0..=6).chain([20]) {
        for n in 0..=t {
            counts(&mut inputs, t, n);
        }
    }
    for t in [u32::MAX, u32::MAX - 3] {
        for p in [0, t / 2, t / 4 * 3, t - 1, t] {
            inputs.push(vec![t, 0, p, p, 0]);
            inputs.push(vec![t, 0, 0, p, 1]);
        }
    }
    for t in 0..=6 {
        for mask in 0..1 << t {
            inputs.push(vec![t, mask]);
        }
    }
    inputs
}

fn fraction(p: u32, n: u32) -> String {
    if n == 0 {
        return format!("{p} of 0");
    }
    format!("{p} of {n} ({:.0} %)", f64::from(p) * 100. / f64::from(n))
}

fn meaning(tag: &str) -> (&str, u8) {
    match tag {
        "GoodEnoughDirect" => ("good enough direct", 0),
        "GoodEnoughWithRepair" => ("good enough with the repair loop", 0),
        "NotGoodEnoughAsIs" => ("not good enough as is", 4),
        "GoodEnoughSoFar" => ("good enough so far", 0),
        "NotGoodEnough" => ("not good enough", 4),
        "Undecided" => ("undecided", 4),
        "NoVerdict" => ("no verdict", 3),
        _ => panic!("unknown result"),
    }
}

// Independently project the immutable report contract from the derived tag.
fn report(model: &Model, input: &[u32], calls: u32) -> Value {
    let [t, n, f, p, q] = *input else {
        unreachable!()
    };
    let tag = model.verdict(input);
    let (words, exit) = meaning(tag);
    let ran = t - n;
    let quick = q == 1;
    let cost = match (p, calls) {
        (0, _) => "no answer was accepted",
        (_, 0) => "0.0 calls, 0 output tokens, 0.0 s",
        _ => "1.0 calls, 7 output tokens, 0.5 s",
    };
    let mut lines = vec![
        "task set: two".to_owned(),
        "check: the text is good".to_owned(),
        "model: stub-model at stub".to_owned(),
        format!(
            "trials: {t}{}, {n} not run",
            if quick { " (quick)" } else { "" }
        ),
        format!("first reply passed: {}", fraction(f, ran)),
        format!("passed within 2 repairs: {}", fraction(p, ran)),
        format!("per accepted answer: {cost}"),
        format!("verdict: {words}"),
    ];
    let why = (tag == "NoVerdict")
        .then(|| format!("{n} of {t} trials did not run, a verdict allows at most one fifth"));
    let mut variant = tag.to_string();
    if let Some(ref why) = why {
        lines.push(format!("  {why}"));
        variant = format!("NoVerdict {{ why: {why:?} }}");
    } else if tag == "NotGoodEnoughAsIs" {
        lines.push("  an optimiser around the instruction is indicated; measure its result with this same command".into());
    }
    json!([variant, words, exit, lines, {
        "task_set":"two","check":"the text is good","model":"stub-model","host":"stub","quick":quick,
        "repairs":2,"trials":t,"not_run":n,"first_passed":f,"passed":p,"calls":calls,
        "output_tokens":7*calls,"seconds":f64::from(calls)/2.,"verdict":words,"why":why
    }])
}

pub fn predict(model: &Model, input: &[u32]) -> Value {
    let [t, mask] = *input else {
        return report(model, input, 0);
    };
    let mut requests = Vec::new();
    let mut judgments = Vec::new();
    let mut passed = 0;
    for i in 0..t {
        if model.stop(i - passed, t) {
            break;
        }
        let letter = if i % 2 == 0 { "a" } else { "b" };
        requests.push(
            json!({"purpose":"test","system":"","user":format!("task {letter}"),
            "max_output_tokens":100, "temperature":null,"structure":null}),
        );
        if mask & (1 << i) == 0 {
            passed += 1;
            judgments.push(json!([letter, "good"]));
        }
    }
    let missing = t - passed;
    let counts = format!("Counts {{ trials: {t}, not_run: {missing}, first_passed: {passed}, passed: {passed}, calls: {passed}, output_tokens: {}, seconds: {:?} }}", passed*7, f64::from(passed)/2.);
    json!([
        requests,
        judgments,
        counts,
        report(model, &[t, missing, passed, passed, 0], passed)
    ])
}

fn counts(inputs: &mut Vec<Vec<u32>>, t: u32, n: u32) {
    for p in 0..=t - n {
        for f in 0..=p {
            inputs.push(vec![t, n, f, p, 0]);
            inputs.push(vec![t, n, f, p, 1]);
        }
    }
}
