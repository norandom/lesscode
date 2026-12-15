// Fixed SG38 environment. Only the final stop predicate and reason read vary.
#[derive(serde::Serialize)]
struct Rule {
    equal: bool,
    stop: &'static str,
    reason_read: &'static str,
}

fn lower(source: &str) -> Result<Rule> {
    let reference = fs::read_to_string("/trial/reference.rs")?;
    let marker = "        if reply.stop ";
    let (fixed, original) = reference.split_once(marker).ok_or("reference shape")?;
    let rest = source
        .strip_prefix(fixed)
        .and_then(|s| s.strip_prefix(marker))
        .ok_or("fixed effects")?;
    let condition = " && !reply.text.trim().is_empty() {\n";
    let (guard, body) = rest.split_once(condition).ok_or("nonblank test")?;
    let (op, variant) = guard.split_once(" Stop::").ok_or("predicate")?;
    let equal = match op {
        "==" => true,
        "!=" => false,
        _ => return Err("operator".into()),
    };
    let stop = match variant {
        "Complete" => "complete",
        "CutOff" => "cut_off",
        "Refused" => "refused",
        _ => return Err("stop".into()),
    };
    let indexed = original.split_once(condition).ok_or("indexed reference")?.1;
    let last = "            asked = repair_request(request, &reply.text, &attempts.last().unwrap().reasons);\n        }\n    }\n}\n";
    let reason_read = if body == indexed {
        "index"
    } else if body == last {
        "last"
    } else {
        return Err("reason read or extra effect".into());
    };
    Ok(Rule {
        equal,
        stop,
        reason_read,
    })
}

fn event(code: u8, index: usize) -> Value {
    let (text, stop) = match code {
        0 => ("blue", json!("complete")),
        1 => ("red", json!("complete")),
        2 => ("short", json!("cut_off")),
        3 => ("no", json!("refused")),
        5 => (" ", json!("complete")),
        6 => ("violet", json!({"other":"filter"})),
        _ => unreachable!("the offline event produces no reply"),
    };
    json!({"text":text,"stop":stop,"input_tokens":10+index,"output_tokens":31+index,
        "reasoning_tokens":null,"cached_input_tokens":null,"structured":null,
        "waits":[],"seconds":0.0,"sent":{"host":"local","model":"script",
        "max_output_tokens":80,"temperature":null,"reasoning_level":null}})
}

fn judge(reply: &Value, judges: &mut Vec<Value>) -> Vec<&'static str> {
    match reply["stop"].as_str() {
        Some("cut_off") => vec!["the reply was cut off before it was complete"],
        Some("refused") => vec!["the request was refused"],
        _ => {
            judges.push(reply.clone());
            if reply["text"] == "blue" {
                vec![]
            } else {
                vec!["wrong", "retry"]
            }
        }
    }
}

fn next_request(rule: &Rule, asked: &mut Value, reply: &Value, reasons: &[&str]) {
    let text = reply["text"].as_str().unwrap();
    if (reply["stop"] == rule.stop) == rule.equal && !text.trim().is_empty() {
        // The current attempt was just appended. Both supported reads select its reasons.
        asked["user"] = json!(format!(
            "color\n\nA previous answer to this request was rejected.\n\nThe rejected answer:\n{text}\n\nWhy it was rejected:\n- {}\n\nWrite the corrected answer.",
            reasons.join("\n- ")
        ));
    }
}

fn predict(rule: &Rule, word: &[u8]) -> Value {
    let mut asked = json!({"purpose":"test","system":"pick","user":"color",
        "max_output_tokens":80,"temperature":null,"structure":null});
    let (mut requests, mut judges, mut attempts) = (Vec::new(), Vec::new(), Vec::new());
    for (index, &code) in word.iter().enumerate() {
        requests.push(asked.clone());
        if code == 4 {
            return json!([
                requests,
                judges,
                attempts,
                "failed",
                "configuration: offline"
            ]);
        }
        let reply = event(code, index);
        let reasons = judge(&reply, &mut judges);
        let passed = reasons.is_empty();
        attempts.push(json!([
            passed,
            reasons,
            reply["stop"],
            10 + index,
            31 + index
        ]));
        if passed {
            return json!([requests, judges, attempts, "accepted", reply]);
        }
        if index + 1 == word.len() || code == 3 {
            return json!([requests, judges, attempts, "rejected", reply]);
        }
        next_request(rule, &mut asked, &reply, &reasons);
    }
    unreachable!("histories have length one through three")
}

fn predictions(path: &str, histories: &[Vec<u8>]) -> Result<(Rule, Vec<Value>)> {
    let rule = lower(&fs::read_to_string(path)?)?;
    let records = histories.iter().map(|word| predict(&rule, word)).collect();
    Ok((rule, records))
}
