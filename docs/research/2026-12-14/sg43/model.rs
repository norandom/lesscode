// The SG8 guard and transitions are supplied. The Java observer runs separately.
include!("expression.rs");
use std::fmt::Write;
use std::fs;

fn enumerate(prefix: &mut Vec<usize>, cases: &mut Vec<Vec<usize>>) {
    cases.push(prefix.clone());
    if prefix.len() < 4 {
        for event in 0..3 {
            prefix.push(event);
            enumerate(prefix, cases);
            prefix.pop();
        }
    }
}

fn census(cases: &[Vec<usize>], guard: &str) -> String {
    let mut text = String::new();
    for word in cases {
        let bindings = word
            .iter()
            .enumerate()
            .map(|(i, e)| format!("(e{i} {e})"))
            .collect::<String>();
        if bindings.is_empty() {
            text.push_str("(simplify 0)\n");
        } else {
            writeln!(
                text,
                "(simplify (let ({bindings}) {}))",
                expression(guard, word.len())
            )
            .unwrap();
        }
    }
    text
}

fn differences(guard: &str) -> String {
    let mut query = String::new();
    for i in 0..4 {
        writeln!(
            query,
            "(declare-const e{i} Int)\n(assert (and (<= 0 e{i}) (< e{i} 3)))"
        )
        .unwrap();
    }
    for n in 0..=4 {
        writeln!(
            query,
            "(push)\n(assert (distinct {} {}))\n(check-sat)\n(pop)",
            expression("closed", n),
            expression(guard, n)
        )
        .unwrap();
    }
    query
}

fn main() -> std::io::Result<()> {
    let mut cases = Vec::new();
    enumerate(&mut vec![], &mut cases);
    let mut words = String::new();
    for word in &cases {
        let events: Vec<_> = word
            .iter()
            .map(|i| ["hasNext", "close", "next"][*i])
            .collect();
        writeln!(
            words,
            "{}",
            if events.is_empty() {
                "root".to_owned()
            } else {
                events.join(",")
            }
        )
        .unwrap();
    }
    fs::write("words", words)?;
    fs::write("base.smt2", census(&cases, "closed"))?;
    for (name, guard) in [
        ("clean", "closed"),
        ("changed", "(and closed (not pending))"),
    ] {
        fs::write(format!("{name}.smt2"), census(&cases, guard))?;
        fs::write(format!("{name}.diff.smt2"), differences(guard))?;
    }
    Ok(())
}
