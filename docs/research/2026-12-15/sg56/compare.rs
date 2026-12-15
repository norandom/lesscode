use crate::{domain, git, hash, lower::Model, save, REPO, ROOT, SOLVER};
use serde_json::{json, Value};
use std::io::Write;
use std::{
    collections::BTreeMap,
    fs,
    path::Path,
    process::{Command, Stdio},
};

fn build(side: &str, rev: &str, out: &Path) -> String {
    let root = format!("{ROOT}/build-{side}");
    let target = format!("{ROOT}/target-{side}");
    let src = Path::new(&root);
    fs::create_dir_all(src.join("src")).unwrap();
    let names = git(&[
        "ls-tree",
        "-r",
        "--name-only",
        rev,
        "--",
        "src",
        "Cargo.toml",
        "Cargo.lock",
    ]);
    let mut files = BTreeMap::new();
    for file in names.lines() {
        let object = format!("{rev}:{file}");
        let bytes = Command::new("git")
            .current_dir(REPO)
            .args(["show", &object])
            .output()
            .unwrap();
        assert!(bytes.status.success());
        if side == "step" {
            assert_eq!(fs::read(file).unwrap(), bytes.stdout, "worker drift {file}");
        }
        fs::write(src.join(file), bytes.stdout).unwrap();
        files.insert(file, hash(src.join(file)));
    }
    assert_eq!(files.len(), 10);
    let built = Command::new("cargo")
        .current_dir(src)
        .args(["build", "--offline", "--locked", "--target-dir", &target])
        .output()
        .unwrap();
    fs::write(out.join(format!("{side}.build.log")), &built.stderr).unwrap();
    assert!(built.status.success(), "build {side}");
    let exe = format!("{target}/debug/lesscode-model");
    save(
        out.join(format!("{side}.build.json")),
        &json!({"revision":rev,"files":files,"executable":hash(&exe)}),
    );
    exe
}

fn observe(exe: &str, inputs: &[Vec<u32>], path: &Path) -> Vec<Value> {
    let data = inputs
        .iter()
        .map(|x| format!("{}\n", json!(x)))
        .collect::<String>();
    let mut child = Command::new("timeout")
        .args(["30", exe])
        .stdin(Stdio::piped())
        .stdout(fs::File::create(path).unwrap())
        .stderr(fs::File::create(path.with_extension("stderr")).unwrap())
        .spawn()
        .unwrap();
    child
        .stdin
        .take()
        .unwrap()
        .write_all(data.as_bytes())
        .unwrap();
    assert!(child.wait().unwrap().success());
    let rows = fs::read_to_string(path)
        .unwrap()
        .lines()
        .map(|s| serde_json::from_str(s).unwrap())
        .collect::<Vec<_>>();
    assert_eq!(rows.len(), inputs.len());
    rows
}

fn encode(pair: &[Vec<Value>; 2]) -> String {
    let mut table = BTreeMap::new();
    let mut smt = String::from("(set-logic QF_LIA)\n(declare-const history Int)\n(assert (or\n");
    for (i, (a, b)) in pair[0].iter().zip(&pair[1]).enumerate() {
        let mut id = |v: &Value| {
            let next = table.len();
            *table.entry(v.to_string()).or_insert(next)
        };
        smt.push_str(&format!(
            " (and (= history {i}) (distinct {} {}))\n",
            id(a),
            id(b)
        ));
    }
    smt + "))\n(check-sat)\n"
}

fn solve(out: &Path, query: &str, name: &str) -> String {
    let path = out.join(format!("{name}.smt2"));
    fs::write(&path, query).unwrap();
    let result = Command::new("timeout")
        .args(["13", SOLVER, "-T:10"])
        .arg(path)
        .output()
        .unwrap();
    fs::write(out.join(format!("{name}.out")), &result.stdout).unwrap();
    assert!(result.status.success() && result.stderr.is_empty());
    String::from_utf8(result.stdout).unwrap().trim().into()
}

fn replay(
    out: &Path,
    names: &[String; 2],
    inputs: &[Vec<u32>],
    observed: &[Vec<Value>; 2],
    i: usize,
) {
    assert_ne!(observed[0][i], observed[1][i]);
    for arm in 0..2 {
        let fresh = observe(
            &names[arm],
            &inputs[i..=i],
            &out.join(format!("replay-{i}-{arm}.json")),
        );
        assert_eq!(observed[arm][i], fresh[0]);
    }
}

fn predictions(
    out: &Path,
    source: &str,
    base: &str,
    label: &str,
    inputs: &[Vec<u32>],
) -> Vec<Value> {
    let model = Model::from(source, base);
    save(out.join(format!("{label}.ir.json")), &json!(model));
    let records = inputs
        .iter()
        .map(|x| domain::predict(&model, x))
        .collect::<Vec<_>>();
    save(out.join(format!("{label}.predicted.json")), &json!(records));
    records
}

fn validate(observed: &[Vec<Value>; 2], expected: &[Vec<Value>; 2]) {
    for arm in 0..2 {
        assert_eq!(observed[arm].len(), expected[arm].len());
        for (i, (a, b)) in observed[arm].iter().zip(&expected[arm]).enumerate() {
            assert_eq!(a, b, "prediction mismatch arm {arm} input {i}");
        }
    }
}

fn check_output(out: &Path, names: &[String; 2], inputs: &[Vec<u32>]) -> bool {
    let stderr = |name: &str| fs::read(out.join(format!("{name}.stderr"))).unwrap();
    assert_eq!(stderr("base"), stderr("repeat"));
    assert!(stderr("base").is_empty());
    if stderr("step").is_empty() {
        return true;
    }
    // Locate the first confirmed effect on a fresh process, even on equal stdout.
    for (i, input) in inputs.iter().enumerate() {
        let single = std::slice::from_ref(input);
        observe(&names[1], single, &out.join("output-step.json"));
        if !stderr("output-step").is_empty() {
            observe(&names[0], single, &out.join("output-base.json"));
            assert!(stderr("output-base").is_empty());
            save(
                out.join("output-witness.json"),
                &json!({"index":i,"word":input,"effect":"stderr"}),
            );
            break;
        }
    }
    false
}

pub fn run(out: &Path, base: &str, step: &str, wrong: bool) -> bool {
    let inputs = domain::cases();
    save(out.join("inputs.json"), &json!(inputs));
    let names = [build("base", base, out), build("step", step, out)];
    let actual = [
        observe(&names[0], &inputs, &out.join("base.jsonl")),
        observe(&names[1], &inputs, &out.join("step.jsonl")),
    ];
    assert!(actual[0] == observe(&names[0], &inputs, &out.join("repeat.jsonl")));
    let diffs = (0..inputs.len())
        .filter(|&i| actual[0][i] != actual[1][i])
        .collect::<Vec<_>>();
    save(out.join("differences.json"), &json!(diffs));
    if let Some(&i) = diffs.first() {
        replay(out, &names, &inputs, &actual, i);
    }
    let quiet = check_output(out, &names, &inputs);
    let src =
        |side: &str| fs::read_to_string(format!("{ROOT}/build-{side}/src/measure.rs")).unwrap();
    let reference = src("base");
    let mut expected = [
        predictions(out, &reference, &reference, "base", &inputs),
        predictions(out, &src("step"), &reference, "step", &inputs),
    ];
    if wrong {
        for arm in &mut expected {
            arm[0] = arm[2].clone();
            save(out.join("wrong-record.json"), &arm[0]);
        }
    }
    assert!(quiet, "unexplained output");
    validate(&actual, &expected);
    let query = encode(&expected);
    assert_eq!(query, encode(&actual));
    let answer = solve(out, &query, "query");
    let mut receipt = json!({"base":base,"revision":step,"cases":inputs.len(),"answer":answer,"differences":diffs.len()});
    match answer.as_str() {
        "sat" => {
            let result = solve(out, &(query + "(get-value (history))\n"), "witness");
            let i = result
                .strip_prefix("sat\n((history ")
                .unwrap()
                .strip_suffix("))")
                .unwrap()
                .parse::<usize>()
                .unwrap();
            replay(out, &names, &inputs, &actual, i);
            receipt["witness"] = json!([i, inputs[i]]);
        }
        "unsat" => assert!(diffs.is_empty()),
        _ => panic!("incomplete answer"),
    }
    save(out.join("receipt.json"), &receipt);
    answer == "unsat"
}
