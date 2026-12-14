use std::collections::BTreeSet;
use std::io::{self, BufRead};

fn main() {
    for line in io::stdin().lock().lines() {
        let chunks: Vec<String> = serde_json::from_str(&line.unwrap()).unwrap();
        let text = chunks.concat();
        let lines: Vec<_> = text.lines().collect();
        let distinct = lines.iter().collect::<BTreeSet<_>>().len();
        println!("{} {}", lines.len(), distinct);
    }
}
