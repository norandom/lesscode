use serde_json::{json, Value};
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
fn read(path: &str) -> String {
    fs::read_to_string(path).unwrap()
}
fn load(path: &str) -> Value {
    serde_json::from_str(&read(path)).unwrap()
}
fn main() {
    let labels = ["base", "shared", "rounding", "helper", "rename"];
    let mut records = BTreeMap::new();
    for a in labels {
        let mut rows = BTreeMap::new();
        for row in read(&format!("arms/{a}/records.jsonl")).lines() {
            let v: Value = serde_json::from_str(row).unwrap();
            let key = if v["empty"] == true {
                "empty"
            } else {
                v["word"].as_str().unwrap()
            };
            assert!(rows.insert(key.to_owned(), v).is_none());
        }
        assert_eq!(rows.len(), 1366);
        records.insert(a, rows);
    }
    assert_eq!(records["base"], records["shared"]);
    assert_eq!(records["shared"], records["rename"]);
    let mut diff = 0;
    let mut unseen = vec![];
    let mut calls_missed = vec![];
    let mut requests_missed = vec![];
    for (word, b) in &records["base"] {
        let r = &records["rounding"][word];
        if b != r {
            diff += 1;
            if b["guard"] == r["guard"] {
                unseen.push(word);
            }
            if b["guard"] == r["guard"] && b["full"]["calls"] == r["full"]["calls"] {
                calls_missed.push(word);
            }
            if b["guard"] == r["guard"] && b["asked"] == r["asked"] {
                requests_missed.push(word);
            }
        }
    }
    assert_eq!(diff, 180);
    let mut count = 0;
    let mut summaries = vec![];
    for n in 0..=5 {
        let dir = format!("run{n}");
        let result = load(&format!("{dir}/result.json"));
        let size = 4usize.pow(n);
        assert_eq!(result["cases"], size);
        let mut reports = vec![];
        for a in labels {
            let report = load(&format!("{dir}/all-{a}.json"));
            let rows = report["reports"].as_array().unwrap();
            let mut seen = BTreeSet::new();
            for row in rows {
                let word = row["word"].as_str().unwrap();
                assert_eq!(word.len(), n as usize);
                assert!(seen.insert(word));
                let record = &records[a][word];
                assert_eq!(row["guard"], record["guard"]);
                let code = ["not_run", "first_passed", "passed"]
                    .iter()
                    .fold(0, |acc, k| acc * 6 + record["guard"][*k].as_u64().unwrap());
                assert_eq!(row["value"], code);
            }
            assert_eq!(seen.len(), size);
            reports.push(report);
        }
        let answer = read(&format!("{dir}/census.txt"));
        let mut tokens = answer
            .split(|c: char| c.is_whitespace() || c == '(' || c == ')')
            .filter(|s| !s.is_empty());
        for i in 0..size {
            assert_eq!(tokens.next(), Some("sat"));
            for (j, a) in labels.iter().enumerate() {
                assert_eq!(tokens.next().unwrap(), format!("arm_{a}"));
                let code = tokens.next().unwrap().parse::<u64>().unwrap();
                assert_eq!(
                    reports[j]["reports"][i]["value"], code,
                    "{a} length {n} id {i}"
                );
                count += 1;
            }
        }
        assert_eq!(tokens.next(), None);
        let mut pairs = vec![];
        for pair in result["comparisons"].as_array().unwrap() {
            let right = pair["right"].as_str().unwrap();
            let expected = match right {
                "rounding" => (2..=4).contains(&n),
                "helper" => n > 0,
                "shared" | "rename" => false,
                _ => panic!(),
            };
            assert_eq!(pair["solver"], if expected { "sat" } else { "unsat" });
            assert_eq!(pair["verdict"], if expected { "different" } else { "same" });
            assert_eq!(pair["modeled_differences"], pair["report_differences"]);
            assert_eq!(pair["unexplained_ids"], json!([]));
            if expected {
                assert_eq!(pair["witness"]["reproduced"], true);
            }
            pairs.push(json!([
                right,
                pair["solver"],
                pair["report_differences"],
                pair["witness"]
            ]));
        }
        summaries.push(json!({"length":n,"cases":size,"pairs":pairs}));
    }
    assert_eq!(count, 6825);
    println!("{}",serde_json::to_string_pretty(&json!({"arm_predictions":count,"full_differences":diff,
        "missed_by_guard":unseen,"missed_even_with_calls":calls_missed,"missed_even_with_requests":requests_missed,"comparisons":summaries})).unwrap());
}
