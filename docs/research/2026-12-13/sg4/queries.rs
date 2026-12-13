// SG4: hand-modeled integer counter transitions. No source extraction claim.
use std::fmt::Write;
use std::fs;

fn main() {
    let mut model = String::from(
        "(set-logic QF_LIA)\n(declare-const n Int)\n(assert (and (>= n 0) (<= n 5)))\n",
    );
    for i in 0..5 {
        writeln!(
            model,
            "(declare-const e{i} Int)\n(assert (and (>= e{i} 0) (<= e{i} 3)))"
        )
        .unwrap();
    }
    for arm in ["old", "new", "fault"] {
        for field in ["done", "miss", "first", "passed", "calls"] {
            writeln!(model, "(define-fun {arm}_{field}0 () Int 0)").unwrap();
        }
        let continue_if = if arm == "fault" { "<" } else { "<=" };
        for i in 0..5 {
            writeln!(model,"(define-fun {arm}_go{i} () Bool (and (< {i} n) ({continue_if} (* 5 {arm}_miss{i}) n)))").unwrap();
            let done = if arm == "old" {
                format!("(ite (= e{i} 3) 0 1)")
            } else {
                "1".into()
            };
            for (field, delta) in [
                ("done", done),
                ("miss", format!("(ite (= e{i} 3) 1 0)")),
                ("first", format!("(ite (= e{i} 0) 1 0)")),
                ("passed", format!("(ite (< e{i} 2) 1 0)")),
                ("calls", format!("(ite (= e{i} 3) 0 (ite (= e{i} 0) 1 2))")),
            ] {
                writeln!(model,"(define-fun {arm}_{field}{} () Int (+ {arm}_{field}{i} (ite {arm}_go{i} {delta} 0)))",i+1).unwrap();
            }
        }
        let add_back = if arm == "old" {
            "0".into()
        } else {
            format!("{arm}_miss5")
        };
        writeln!(
            model,
            "(define-fun {arm}_not_run () Int (+ (- n {arm}_done5) {add_back}))"
        )
        .unwrap();
    }
    for other in ["new", "fault"] {
        let mut query = model.clone();
        query.push_str("(assert (or");
        for field in [
            "not_run", "first5", "passed5", "calls5", "go0", "go1", "go2", "go3", "go4",
        ] {
            write!(query, " (distinct old_{field} {other}_{field})").unwrap();
        }
        query.push_str("))\n(check-sat)\n");
        if other == "fault" {
            query.push_str("(get-value (n e0 e1 e2 e3 e4))\n");
        }
        fs::write(format!("{other}.smt2"), query).unwrap();
    }
    // Each line of observed.tsv is one word and four actual counters per arm.
    let rows = fs::read_to_string("observed.tsv").unwrap();
    let rows = rows.lines().collect::<Vec<_>>();
    assert_eq!(rows.len(), 1365);
    for (batch, lines) in rows.chunks(100).enumerate() {
        let mut query = model.clone();
        for row in lines {
            let mut cells = row.split('\t');
            let word = cells.next().unwrap();
            writeln!(query, "(push)\n(assert (= n {}))", word.len()).unwrap();
            for (i, event) in word.chars().enumerate() {
                assert!(matches!(event, '0'..='3'));
                writeln!(query, "(assert (= e{i} {event}))").unwrap();
            }
            query.push_str("(assert (or");
            for arm in ["old", "new", "fault"] {
                for field in ["not_run", "first5", "passed5", "calls5"] {
                    let actual = cells.next().unwrap().parse::<u32>().unwrap();
                    write!(query, " (distinct {arm}_{field} {actual})").unwrap();
                }
            }
            assert!(cells.next().is_none());
            query.push_str("))\n(check-sat)\n(pop)\n");
        }
        fs::write(format!("check-{batch}.smt2"), query).unwrap();
    }
}
