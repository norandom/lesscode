use lesscode_core::specimen_runner::sha256_hex_bytes;
use serde_json::Value;
use std::io::{self, BufRead};

fn allowed(v: &Value) -> bool {
    match v {
        Value::Array(values) => values.iter().all(allowed),
        Value::Object(map) => map.values().all(allowed),
        Value::Number(n) => n.is_i64(),
        _ => true,
    }
}

fn main() {
    for line in io::stdin().lock().lines() {
        let wire: Vec<u8> = serde_json::from_str(&line.unwrap()).unwrap();
        let value = serde_json::from_slice::<Value>(&wire);
        let result = value.ok().filter(allowed).and_then(|v| {
            let bytes = serde_json::to_vec(&v).unwrap();
            (wire == bytes).then(|| sha256_hex_bytes(&bytes))
        });
        println!("{}", result.as_deref().unwrap_or("refuse"));
    }
}
