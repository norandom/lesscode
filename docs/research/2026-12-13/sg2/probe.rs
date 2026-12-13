// SG2 only. The inputs are two frozen, trusted adapter source files.
use std::{fs, process::Command};

fn fragment(rev: &str) -> String {
    let src = fs::read_to_string(format!("{rev}/tools/guide-optimizer/src/adapter.rs")).unwrap();
    let tail = src.split_once("let verdict = match ").unwrap().1;
    format!(
        "match {}",
        tail.split_once("};").unwrap().0.to_string() + "}"
    )
}

// Accept only the observed grammar. Never infer an unrecognized guard.
fn lower(body: &str) -> Option<String> {
    let s: String = body.chars().filter(|c| !c.is_whitespace()).collect();
    let mut arms = s
        .strip_prefix("matchstop.take(){")
        .or_else(|| s.strip_prefix("matchreply.stop{"))?;
    let mut term = "ok".to_owned();
    for (tag, id) in [("CutOff", 1), ("Refused", 2)] {
        let prefix = format!("Stop::{tag}=>");
        let wrapped = format!("Some(Stop::{tag})=>");
        if let Some(tail) = arms
            .strip_prefix(&prefix)
            .or_else(|| arms.strip_prefix(&wrapped))
        {
            let tail = tail.strip_prefix('{').unwrap_or(tail);
            let tail = tail.strip_prefix("failed(\"")?;
            let (literal, tail) = tail.split_once("\".into())")?;
            if literal.contains('"') {
                return None;
            }
            arms = tail.strip_prefix('}').or_else(|| tail.strip_prefix(','))?;
            term = format!("(and (distinct stop {id}) {term})");
        }
    }
    matches!(
        arms,
        "_=>judge(task,&pack_text(text)),}" | "_=>judge(task,&pack_text(&reply.text)),}"
    )
    .then_some(term)
}

fn concrete(body: &str, name: &str) {
    let code = r#"
    use std::cell::Cell;
    #[derive(Copy,Clone)] enum Stop{Complete,CutOff,Refused}
    struct Reply{stop:Stop,text:String}
    fn failed(_:String)->bool{false}
    fn pack_text(t:&str)->String{t.into()}
    fn judge(task:bool,_:&str)->bool{task}
    fn main(){
        let mut args=std::env::args().skip(1);
        let tag=match args.next().unwrap().as_str(){
            "0"=>Stop::Complete,"1"=>Stop::CutOff,"2"=>Stop::Refused,_=>panic!()
        };
        let task=args.next().unwrap().parse::<bool>().unwrap();
        let reply=Reply{stop:tag,text:String::new()};
        let text=&reply.text;
        let stop=Cell::new(Some(tag));
        let result=FRAGMENT;
        println!("{result}");
    }"#
    .replace("FRAGMENT", body);
    fs::write(format!("{name}.rs"), code).unwrap();
    assert!(Command::new("rustc")
        .args(["-Awarnings", &format!("{name}.rs"), "-o", name])
        .status()
        .unwrap()
        .success());
}
fn run(name: &str, stop: &str, ok: &str) -> bool {
    let out = Command::new(format!("./{name}"))
        .args([stop, ok])
        .output()
        .unwrap();
    assert!(out.status.success());
    String::from_utf8(out.stdout)
        .unwrap()
        .trim()
        .parse()
        .unwrap()
}
fn solve(name: &str, q: &str) -> String {
    let path = format!("{name}.smt2");
    fs::write(&path, q).unwrap();
    let out = Command::new("timeout")
        .args(["10", "./z3/usr/bin/z3", &path])
        .output()
        .unwrap();
    assert!(out.status.success(), "{out:?}");
    let answer = String::from_utf8(out.stdout).unwrap();
    println!("{name}: {}", answer.trim());
    answer
}
fn main() {
    let original = fragment("214c2a1");
    let clean = fragment("48010b5");
    let fault = clean
        .lines()
        .filter(|l| !l.contains("Stop::Refused =>"))
        .collect::<Vec<_>>()
        .join("\n");
    assert!(lower(&clean.replace("Stop::Refused =>", "Stop::Refused if task =>")).is_none());
    let arms = [("base", original), ("clean", clean), ("fault", fault)];
    let mut prelude=String::from("(declare-const stop Int)\n(declare-const ok Bool)\n(assert (and (>= stop 0) (<= stop 2)))\n");
    for (name, body) in &arms {
        let term = lower(body).unwrap();
        concrete(body, name);
        prelude += &format!("(define-fun {name} () Bool {term})\n");
    }
    let mut differing = 0;
    let mut bad_model = 0;
    for stop in ["0", "1", "2"] {
        for ok in ["false", "true"] {
            let [a, b, c] = arms.each_ref().map(|(name, _)| run(name, stop, ok));
            assert_eq!(a, b);
            differing += usize::from(a != c);
            bad_model += usize::from(!a);
            let q=format!("{prelude}(assert (= stop {stop}))(assert (= ok {ok}))(assert (or (distinct base {a}) (distinct clean {b}) (distinct fault {c})))(check-sat)");
            assert_eq!(solve(&format!("cell-{stop}-{ok}"), &q).trim(), "unsat");
        }
    }
    assert_eq!(differing, 1);
    assert!(bad_model > 0);
    println!("differences={differing} constant-success errors per clean arm={bad_model} unsupported guard refused");
    assert_eq!(
        solve(
            "same",
            &format!("{prelude}(assert (distinct base clean))(check-sat)")
        )
        .trim(),
        "unsat"
    );
    let witness = solve(
        "counterexample",
        &format!("{prelude}(assert (distinct base fault))(check-sat)(get-value (stop ok))"),
    );
    let plain = witness.replace(['(', ')'], " ");
    let fields = plain.split_whitespace().collect::<Vec<_>>();
    let ["sat", "stop", stop, "ok", ok] = fields.as_slice() else {
        panic!()
    };
    let [a, b, c] = arms.each_ref().map(|(name, _)| run(name, stop, ok));
    assert_eq!(a, b);
    assert_ne!(a, c);
    println!("fresh replay: base={a} clean={b} fault={c}");
}
