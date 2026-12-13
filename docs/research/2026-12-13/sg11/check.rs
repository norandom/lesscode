use std::process::Command;

fn load(path: &str) -> Value {
    serde_json::from_str(&read(path)).unwrap()
}

fn validate(census: &str, rows: &[Vec<Value>], size: usize) -> Vec<usize> {
    let mut tokens = census
        .split(|c: char| c.is_whitespace() || c == '(' || c == ')')
        .filter(|s| !s.is_empty());
    let mut differences = Vec::new();
    for i in 0..size {
        assert_eq!(tokens.next(), Some("sat"));
        for (arm, name) in rows.iter().zip(["arm_base", "arm_edit"]) {
            assert_eq!(arm.len(), size);
            assert_eq!(arm[i]["id"], i);
            assert_eq!(tokens.next(), Some(name));
            let prediction: u64 = tokens.next().unwrap().parse().unwrap();
            assert_eq!(arm[i]["value"], prediction, "model mismatch {name} row {i}");
            assert!(arm[i]["record"].is_object());
        }
        assert_eq!(rows[0][i]["word"], rows[1][i]["word"]);
        if rows[0][i]["record"] != rows[1][i]["record"] {
            differences.push(i);
        }
    }
    assert!(tokens.next().is_none());
    differences
}

fn main() {
    let root = std::env::current_dir().unwrap().display().to_string();
    let solver = digest("/trial/z3/usr/bin/z3");
    let base = read("base/model/src/measure.rs");
    let mut pins = vec![];
    let mut plans = vec![];
    for label in ["base", "edit"] {
        let path = format!("{root}/{label}");
        let m = format!("{path}/model/src/measure.rs");
        let g = format!("{path}/model/src/guard.rs");
        let run = format!("{path}/run");
        let plan = extract(&read(&m), &read(&g), &base).expect("unsupported source");
        pins.extend([digest(&m), digest(&g), digest(&run)]);
        plans.push((label, run, plan));
    }
    let mut total = 0;
    for n in 0..=5 {
        let arms = plans
            .iter()
            .map(|(label, run, plan)| {
                let mut expr = plan.smt(n);
                if std::env::var_os("SG_WRONG").is_some() {
                    expr = format!("(+ 1 {expr})");
                }
                json!({"label":label,"expression":expr,"command":[run,"{inputs}","{output}"]})
            })
            .collect::<Vec<_>>();
        let mut symbols = (0..n)
            .map(|i| json!({"name":format!("e{i}"),"min":0,"max":3}))
            .collect::<Vec<_>>();
        if n == 0 {
            symbols.push(json!({"name":"dummy","min":0,"max":0}));
        }
        let events = (0..n).map(|i| format!("{{e{i}}}")).collect::<Vec<_>>();
        let target = json!({"symbols":symbols,"sort":"Int","solver":solver,"arms":arms,
            "pins":pins,"case":{"id":"{id}","events":events},"compare":[["base","edit"]]});
        let file = format!("n{n}.json");
        let dir = format!("run{n}");
        assert!(!std::path::Path::new(&dir).exists(), "stale output");
        fs::write(&file, serde_json::to_vec_pretty(&target).unwrap()).unwrap();
        let status = Command::new("timeout")
            .args([
                "60",
                "core",
                "deconvolute",
                "bound-check",
                "--target",
                &format!("{root}/{file}"),
                "--out",
                &format!("{root}/{dir}"),
            ])
            .status()
            .unwrap();
        let result = load(&format!("{dir}/result.json"));
        assert_eq!(result["target_sha256"], digest(&file)["sha256"]);
        assert_eq!(result["solver"]["sha256"], solver["sha256"]);
        let size = 4usize.pow(n as u32);
        assert_eq!(result["cases"], size);
        let rows = ["base", "edit"].map(|a| {
            load(&format!("{dir}/all-{a}.json"))["reports"]
                .as_array()
                .unwrap()
                .clone()
        });
        let diff = validate(&read(&format!("{dir}/census.txt")), &rows, size);
        let pair = &result["comparisons"][0];
        assert_eq!(pair["difference_ids"], json!(diff));
        assert_eq!(pair["unexplained_ids"], json!([]));
        assert_eq!(status.code(), Some(i32::from(!diff.is_empty())));
        if diff.is_empty() {
            assert_eq!(pair["solver"], "unsat");
            assert_eq!(pair["verdict"], "same");
        } else {
            assert_eq!(pair["solver"], "sat");
            assert_eq!(pair["verdict"], "different");
            assert_eq!(pair["witness"]["reproduced"], true);
            let id = pair["witness"]["id"].as_u64().unwrap() as usize;
            assert!(diff.contains(&id));
            println!(
                "witness {} attempts {} -> {}",
                rows[0][id]["word"], rows[0][id]["attempts"], rows[1][id]["attempts"]
            );
        }
        total += diff.len();
        println!("length {n} cases {size} differences {}", diff.len());
    }
    println!("full differences {total}");
    std::process::exit(i32::from(total != 0));
}
