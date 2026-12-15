use lesscode_model::measure::{Counts, Measured, measure};
use lesscode_model::repair::{self, REPAIRS};
use lesscode_model::taskset::{Task, TaskSet};
use lesscode_model::{CallError, CallRequest, Reply, Sent, Stop};
use serde_json::{json, Value};
use std::io::{self, BufRead};

fn report(counts: Counts, quick: bool) -> Value {
    let m = Measured {
        task_set: "two".into(), check: "the text is good".into(),
        model: "stub-model".into(), host: "stub".into(), repairs: REPAIRS, quick, counts,
    };
    let v = m.verdict();
    json!([format!("{v:?}"), v.words(), v.exit(), m.lines(), m.json()])
}

fn observe(input: &[u32]) -> Value {
    match *input {
        [trials, not_run, first_passed, passed, quick] => report(
            Counts { trials, not_run, first_passed, passed, ..Counts::default() }, quick == 1
        ),
        [trials, mask] => {
            let mut requests = Vec::new();
            let mut call = |r: &CallRequest| {
                let failed = mask & (1 << requests.len()) != 0;
                requests.push(r.clone());
                if failed { refused() } else { reply("good") }
            };
            let mut judges = Vec::new();
            let mut check = |task: &Task, text: &str| {
                judges.push(json!([task.id, text]));
                repair::Verdict { passed: true, reasons: vec![] }
            };
            let counts = measure(&mut call, &two_tasks(), &mut check, trials, REPAIRS);
            json!([requests, judges, format!("{counts:?}"), report(counts, false)])
        }
        _ => panic!("outside domain"),
    }
}

fn main() {
    for line in io::stdin().lock().lines() {
        let input: Vec<u32> = serde_json::from_str(&line.unwrap()).unwrap();
        println!("{}", observe(&input));
    }
}
