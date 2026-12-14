use lesscode_model::{CallError, CallRequest, Reply, Sent, Stop};
use lesscode_model::repair::{with_repairs, Outcome, Verdict};
use serde_json::{json, Value};
use std::io::{self, BufRead};

fn observe(word: &[u8]) -> Value {
    let request = CallRequest {
        purpose: "test".into(), system: "pick".into(), user: "color".into(),
        max_output_tokens: 80, temperature: None, structure: None,
    };
    let mut requests = Vec::new();
    let mut judges = Vec::new();
    let mut call = |asked: &CallRequest| {
        let i = requests.len();
        requests.push(asked.clone());
        let Some(&event) = word.get(i) else {
            return Err(CallError::Config("script exhausted".into()));
        };
        let (text, stop) = match event {
            0 => ("blue", Stop::Complete),
            1 => ("red", Stop::Complete),
            2 => ("short", Stop::CutOff),
            3 => ("no", Stop::Refused),
            4 => return Err(CallError::Config("offline".into())),
            5 => (" ", Stop::Complete),
            6 => ("violet", Stop::Other("filter".into())),
            _ => unreachable!(),
        };
        Ok(Reply {
            text: text.into(), stop, input_tokens: 10+i as u64, output_tokens: 31+i as u64,
            reasoning_tokens: None, cached_input_tokens: None, structured: None,
            waits: vec![], seconds: 0.0, reported_model: None,
            sent: Sent { host: "local".into(), model: "script".into(),
                         max_output_tokens: 80, temperature: None, reasoning_level: None },
        })
    };
    let mut check = |reply: &Reply| {
        judges.push(reply.clone());
        let passed = reply.text == "blue";
        Verdict { passed, reasons: if passed { vec![] } else { vec!["wrong".into(), "retry".into()] } }
    };
    let result = with_repairs(&mut call, &request, &mut check, word.len()-1);
    let (end, value, attempts) = match result {
        Outcome::Accepted { reply, attempts } => ("accepted", json!(reply), attempts),
        Outcome::Rejected { last, attempts } => ("rejected", json!(last), attempts),
        Outcome::Failed { error, attempts } => ("failed", json!(error.reason()), attempts),
    };
    let attempts: Vec<_> = attempts.iter().map(|a|
        json!([a.passed, a.reasons, a.stop, a.input_tokens, a.output_tokens])
    ).collect();
    json!([requests, judges, attempts, end, value])
}

fn main() {
    for line in io::stdin().lock().lines() {
        let word: Vec<u8> = serde_json::from_str(&line.unwrap()).unwrap();
        println!("{}", observe(&word));
    }
}
