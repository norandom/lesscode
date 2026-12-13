// Appended to the SG4 scripted test helpers in a disposable Rust example.
fn main() {
    let args: Vec<_> = std::env::args().collect();
    let cases: Vec<Value> = serde_json::from_slice(&std::fs::read(&args[1]).unwrap()).unwrap();
    let reports: Vec<Value> = cases
        .iter()
        .map(|case| {
            let word = case["events"]
                .as_array()
                .unwrap()
                .iter()
                .map(|v| char::from_digit(v.as_u64().unwrap() as u32, 4).unwrap())
                .collect::<String>();
            let row = visit(&word, false);
            let counts = &row["guard"];
            // Base six is injective for three fields in 0..=5.
            let code = ["not_run", "first_passed", "passed"]
                .iter()
                .fold(0, |acc, key| {
                    let v = counts[*key].as_u64().unwrap();
                    assert!(v <= 5);
                    6 * acc + v
                });
            json!({"id":case["id"], "value":code, "word":word, "guard":counts})
        })
        .collect();
    std::fs::write(
        &args[2],
        serde_json::to_vec(&json!({"reports":reports})).unwrap(),
    )
    .unwrap();
}
