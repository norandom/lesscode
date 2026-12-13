use std::{
    io::Write,
    process::{Command, Stdio},
};

extern "C" {
    fn original(x: u64) -> u64;
    fn clean(x: u64) -> u64;
    fn adverse(x: u64) -> u64;
    fn dictionary(x: u32) -> u64;
}

fn solve(query: &str) -> String {
    let mut child = Command::new("timeout")
        .args(["10", "./usr/bin/z3", "-in"])
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()
        .unwrap();
    let mut input = child.stdin.take().unwrap();
    writeln!(input, "{}\n{}", include_str!("model.smt2"), query).unwrap();
    drop(input);
    let output = child.wait_with_output().unwrap();
    assert!(output.status.success());
    String::from_utf8(output.stdout).unwrap()
}

fn hex(s: &str) -> u64 {
    u64::from_str_radix(s.strip_prefix("#x").unwrap(), 16).unwrap()
}

fn main() {
    let proof = solve(
        "(declare-const x U)
        (push)
        (assert (distinct (original x) (clean x)))
        (check-sat)
        (pop)
        (assert (bvule x #x00000000ffffffff))
        (assert (distinct (original x) (adverse x)))
        (check-sat)
        (get-value (x))",
    );
    print!("{proof}");
    let w = hex(proof
        .trim()
        .strip_prefix("unsat\nsat\n((x ")
        .unwrap()
        .strip_suffix("))")
        .unwrap());
    let id = unsafe { dictionary(u32::try_from(w).unwrap()) };
    let mut inputs = vec![0, u64::MAX, 0x12345678, w];
    for bit in 0..64 {
        inputs.extend([1u64 << bit, !(1u64 << bit)]);
    }
    let mut query = String::new();
    for x in &inputs {
        for name in ["original", "clean", "adverse"] {
            query.push_str(&format!("(simplify ({name} #x{x:016x}))\n"));
        }
    }
    let values = solve(&query);
    let mut predictions = values.lines().map(hex);
    let mut failures = 0;
    let arm = std::env::args().nth(1).unwrap();
    for (i, &x) in inputs.iter().enumerate() {
        let [a, b, c] = unsafe { [original(x), clean(x), adverse(x)] };
        for actual in [a, b, c] {
            assert_eq!(predictions.next(), Some(actual), "input {x:#x}");
        }
        assert_eq!(a, b);
        failures += usize::from(a != c);
        if i == 3 {
            assert_ne!(a, c);
            assert_eq!(
                match arm.as_str() {
                    "original" => a,
                    "clean" => b,
                    "adverse" => c,
                    _ => unreachable!(),
                },
                id
            );
            println!("original={a:#010x} clean={b:#010x} adverse={c:#010x} DICTID={id:#010x}");
        }
    }
    assert_eq!(predictions.next(), None);
    println!(
        "{} cases, {} model matches, {failures} adverse differences",
        inputs.len(),
        inputs.len() * 3
    );
}
