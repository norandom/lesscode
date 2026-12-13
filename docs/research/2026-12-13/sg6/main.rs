// SG6 only. Rust AST subset for the pinned measurement loop and its counter.
// Stop lowering is shared with SG5. The event alphabet comes from the test.
mod stop;
use quote::ToTokens;
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::{collections::BTreeMap, fs};
use syn::{parse_quote, Expr, Item, Pat, Stmt};

type Fields = BTreeMap<String, [u32; 4]>;
fn text(x: &impl ToTokens) -> String {
    x.to_token_stream().to_string().replace(' ', "")
}
fn measure(s: &str) -> Option<syn::ItemFn> {
    let mut found = syn::parse_file(s)
        .ok()?
        .items
        .into_iter()
        .filter_map(|item| match item {
            Item::Fn(f) if f.sig.ident == "measure" => Some(f),
            _ => None,
        });
    let f = found.next()?;
    found.next().is_none().then_some(f)
}
fn method(s: &str) -> Option<syn::ImplItemFn> {
    let mut found = vec![];
    for item in syn::parse_file(s).ok()?.items {
        if let Item::Impl(i) = item {
            if i.trait_.is_some() || text(&i.self_ty) != "TrialCounts" {
                continue;
            }
            for member in i.items {
                if let syn::ImplItem::Fn(f) = member {
                    if f.sig.ident == "add" {
                        found.push(f)
                    }
                }
            }
        }
    }
    let [f] = found.as_slice() else { return None };
    let signature: syn::Signature = parse_quote!(fn add(&mut self,outcome:&Outcome));
    (f.sig == signature).then(|| f.clone())
}
fn update(expr: &Expr, events: &[usize], fields: &mut Fields) -> Option<()> {
    if let Expr::Block(b) = expr {
        for stmt in &b.block.stmts {
            let Stmt::Expr(e, _) = stmt else { return None };
            update(e, events, fields)?;
        }
        return Some(());
    }
    let Expr::Binary(b) = expr else { return None };
    if !matches!(b.op, syn::BinOp::AddAssign(_)) {
        return None;
    }
    let increments = fields.get_mut(&text(&b.left))?;
    let rhs = text(&b.right);
    for &event in events {
        let v = match rhs.as_str() {
            "1" => 1,
            "u32::from(attempts.len()==1)" | "u32::from(attempts.len()==2)" if event < 2 => {
                let expected = if rhs.ends_with("1)") { 1 } else { 2 };
                u32::from(event + 1 == expected)
            }
            _ => return None,
        };
        increments[event] += v;
        if increments[event] > 1 {
            return None;
        }
    }
    Some(())
}
fn transitions(stmts: &[Stmt], fields: &mut Fields) -> Option<()> {
    let (last, before) = stmts.split_last()?;
    for s in before {
        let Stmt::Expr(e, _) = s else { return None };
        update(e, &[0, 1, 2, 3], fields)?;
    }
    let Stmt::Expr(Expr::Match(m), _) = last else {
        return None;
    };
    if text(&m.expr) != "outcome" {
        return None;
    }
    let mut seen = [false; 4];
    for a in &m.arms {
        if a.guard.is_some() || !a.attrs.is_empty() {
            return None;
        }
        let events: &[usize] = match text(&a.pat).as_str() {
            "Outcome::Accepted{attempts,..}" => &[0, 1],
            "Outcome::Rejected{..}" => &[2],
            "Outcome::Failed{..}" => &[3],
            _ => return None,
        };
        for &i in events {
            if seen[i] {
                return None;
            }
            seen[i] = true;
        }
        update(&a.body, events, fields)?;
    }
    seen.iter().all(|v| *v).then_some(())
}
type Names = BTreeMap<String, String>;
fn project(e: &Expr, vars: &Names) -> Option<String> {
    if let Expr::Binary(b) = e {
        let op = match b.op {
            syn::BinOp::Add(_) => "+",
            syn::BinOp::Sub(_) => "-",
            _ => return None,
        };
        return Some(format!(
            "({op} {} {})",
            project(&b.left, vars)?,
            project(&b.right, vars)?
        ));
    }
    vars.get(&text(e)).cloned()
}
struct Plan {
    fields: Fields,
    stop: String,
    projection: Vec<String>,
}
fn extract(source: &str, guard: &str, reference: &str) -> Option<Plan> {
    let f = measure(source)?;
    let frozen = measure(reference)?;
    let [init, binding, Stmt::Expr(Expr::ForLoop(loop_), _), tail @ ..] = f.block.stmts.as_slice()
    else {
        return None;
    };
    let Stmt::Expr(Expr::ForLoop(old), _) = &frozen.block.stmts[2] else {
        return None;
    };
    let body = &loop_.body.stmts;
    // Freeze the unmodeled task lookup, reply billing and call boundary.
    if f.sig != frozen.sig
        || init != &frozen.block.stmts[0]
        || loop_.expr != old.expr
        || loop_.pat != old.pat
        || body.len() != 5
        || body[1..4] != old.body.stmts[1..4]
        || !matches!(&body[0], Stmt::Expr(Expr::If(_), _))
    {
        return None;
    }
    let mut fields = Fields::new();
    let mut names = Names::new();
    names.insert("trials".into(), "N".into());
    let miss;
    if binding == &frozen.block.stmts[1] {
        for k in ["ran", "failed", "counts.first_passed", "counts.passed"] {
            fields.insert(k.into(), [0; 4]);
        }
        miss = "failed".to_owned();
        transitions(&body[4..], &mut fields)?;
    } else {
        let Stmt::Local(b) = binding else { return None };
        let Pat::Ident(p) = &b.pat else { return None };
        if p.mutability.is_none()
            || p.by_ref.is_some()
            || p.subpat.is_some()
            || text(&b.init.as_ref()?.expr) != "crate::guard::TrialCounts::default()"
        {
            return None;
        }
        let name = p.ident.to_string();
        if [
            "counts", "trials", "trial", "set", "outcome", "task", "counted",
        ]
        .contains(&name.as_str())
            || text(&body[4]) != format!("{name}.add(&outcome);")
        {
            return None;
        }
        for k in ["trials", "not_run", "first_passed", "passed"] {
            fields.insert(format!("self.{k}"), [0; 4]);
        }
        transitions(&method(guard)?.block.stmts, &mut fields)?;
        fields = fields
            .into_iter()
            .map(|(k, v)| (k.replacen("self.", &format!("{name}."), 1), v))
            .collect();
        miss = format!("{name}.not_run");
    }
    for (i, key) in fields.keys().enumerate() {
        names.insert(key.clone(), format!("s{i}"));
    }
    let condition = stop::lower(source, &miss)?.replace("MISS", names.get(&miss)?);
    let (last, assignments) = tail.split_last()?;
    if text(last) != "counts" {
        return None;
    }
    for s in assignments {
        let Stmt::Expr(Expr::Assign(a), _) = s else {
            return None;
        };
        let dest = text(&a.left);
        if !matches!(
            dest.as_str(),
            "counts.not_run" | "counts.first_passed" | "counts.passed"
        ) {
            return None;
        }
        let term = project(&a.right, &names)?;
        if names.insert(dest, term).is_some() {
            return None;
        }
    }
    let projection = ["counts.not_run", "counts.first_passed", "counts.passed"]
        .iter()
        .map(|k| names.get(*k).cloned())
        .collect::<Option<Vec<_>>>()?;
    Some(Plan {
        fields,
        stop: condition,
        projection,
    })
}
impl Plan {
    fn smt(&self, n: usize) -> String {
        let mut term = self
            .projection
            .iter()
            .fold("0".to_string(), |acc, k| format!("(+ (* 6 {acc}) {k})"));
        for step in (0..n).rev() {
            let mut vars = String::new();
            for (i, events) in self.fields.values().enumerate() {
                let [a, b, c, d] = events;
                let delta = format!(
                    "(ite (= e{step} 0) {a} (ite (= e{step} 1) {b} (ite (= e{step} 2) {c} {d})))"
                );
                vars += &format!("(s{i} (+ s{i} (ite go {delta} 0)))");
            }
            term = format!("(let ((go {})) (let ({vars}) {term}))", self.stop);
        }
        let init = (0..self.fields.len())
            .map(|i| format!("(s{i} 0)"))
            .collect::<String>();
        format!("(let ((n {n}) (N {n}) {init}) {term})")
    }
}
fn read(path: &str) -> String {
    fs::read_to_string(path).unwrap()
}
fn digest(path: &str) -> Value {
    json!({"path":path,"sha256":Sha256::digest(fs::read(path).unwrap()).iter().map(|b|format!("{b:02x}")).collect::<String>()})
}
fn main() {
    let base = read("arms/base/measure.rs");
    let shared = read("arms/shared/measure.rs");
    let guard = read("arms/shared/guard.rs");
    for (label, src, g) in [
        (
            "unbound receiver",
            shared.replace("observed.add", "unknown.add"),
            guard.clone(),
        ),
        (
            "shadow",
            shared.replace(
                "observed.add",
                "let mut observed=crate::guard::TrialCounts::default(); observed.add",
            ),
            guard.clone(),
        ),
        (
            "unknown write",
            shared.clone(),
            guard.replace("self.trials += 1;", "self.trials *= 2;"),
        ),
    ] {
        assert!(extract(&src, &g, &base).is_none());
        println!("rejected {label}");
    }
    let mut plans = vec![];
    let mut pins = vec![];
    for label in ["base", "shared", "rounding", "helper", "rename"] {
        let path = format!("/trial/arms/{label}");
        let m = format!("{path}/measure.rs");
        let g = format!("{path}/guard.rs");
        let run = format!("{path}/run");
        let plan = extract(&read(&m), &read(&g), &base).expect(label);
        println!(
            "{label} {:?} {} {:?}",
            plan.fields, plan.stop, plan.projection
        );
        pins.extend([digest(&m), digest(&g), digest(&run)]);
        plans.push((label, run, plan));
    }
    for n in 0..=5 {
        let arms = plans
            .iter()
            .map(|(label, run, plan)| {
                json!({
                    "label":label,"expression":plan.smt(n),"command":[run,"{inputs}","{output}"]
                })
            })
            .collect::<Vec<_>>();
        let mut symbols = (0..n)
            .map(|i| json!({"name":format!("e{i}"),"min":0,"max":3}))
            .collect::<Vec<_>>();
        if n == 0 {
            symbols.push(json!({"name":"dummy","min":0,"max":0}));
        }
        let events = (0..n).map(|i| format!("{{e{i}}}")).collect::<Vec<_>>();
        let target = json!({"symbols":symbols,"sort":"Int","solver":digest("/trial/z3/usr/bin/z3"),
            "arms":arms,"pins":pins,"case":{"id":"{id}","events":events},
            "compare":[["base","shared"],["base","rounding"],["shared","helper"],["shared","rename"]]});
        fs::write(
            format!("n{n}.json"),
            serde_json::to_vec_pretty(&target).unwrap(),
        )
        .unwrap();
    }
}
