// A closed expression language. Reject unhandled syntax even on an untaken edge.
use quote::ToTokens;
use serde::Serialize;
use std::collections::BTreeMap;
use syn::{spanned::Spanned, Expr, Item, Stmt};

fn tokens(t: &impl ToTokens) -> String {
    t.to_token_stream().to_string()
}

#[derive(Debug, Serialize)]
pub struct Op {
    at: (usize, usize),
    kind: String,
    args: Vec<Op>,
}

fn op(t: &impl Spanned, kind: &str, args: Vec<Op>) -> Op {
    let p = t.span().start();
    Op {
        at: (p.line, p.column),
        kind: kind.into(),
        args,
    }
}

fn one(b: &syn::Block) -> &Expr {
    let [Stmt::Expr(e, None)] = b.stmts.as_slice() else {
        panic!("extra statement or write at {:?}", b.span().start())
    };
    e
}

fn conditional(c: &syn::ExprIf, yes: Op, no: Op) -> Op {
    op(c, "if", vec![lower(&c.cond), yes, no])
}

fn leaf(e: &Expr) -> Op {
    let text = tokens(e);
    let known = [
        "GoodEnoughSoFar",
        "Undecided",
        "NotGoodEnough",
        "GoodEnoughDirect",
        "GoodEnoughWithRepair",
        "NotGoodEnoughAsIs",
    ];
    if let Some(name) = text.strip_prefix("Verdict :: ") {
        assert!(known.contains(&name));
        return op(e, &format!("tag:{name}"), vec![]);
    }
    op(e, &format!("get:{text}"), vec![])
}

fn lower(e: &Expr) -> Op {
    let sub = |x: &Expr| lower(x);
    match e {
        Expr::Lit(x) => {
            let syn::Lit::Int(n) = &x.lit else {
                panic!("literal")
            };
            assert!(n.suffix().is_empty());
            op(x, &format!("int:{}", n.base10_digits()), vec![])
        }
        Expr::Binary(x) => {
            let k = tokens(&x.op);
            assert!(
                ["*", "-", ">", ">=", "<", "<=", "==", "!=", "||", "&&"].contains(&k.as_str()),
                "unsupported operator at {:?}",
                x.span().start()
            );
            op(x, &k, vec![sub(&x.left), sub(&x.right)])
        }
        Expr::Path(_) => leaf(e),
        Expr::Field(x) if matches!(*x.base, Expr::Path(_)) => leaf(e),
        Expr::Paren(x) => sub(&x.expr),
        Expr::Reference(x) if x.mutability.is_none() => sub(&x.expr),
        Expr::If(x) => conditional(
            x,
            sub(one(&x.then_branch)),
            sub(&x.else_branch.as_ref().unwrap().1),
        ),
        Expr::Block(x) if x.label.is_none() => sub(one(&x.block)),
        _ => lower_call_or_result(e),
    }
}

fn lower_call_or_result(e: &Expr) -> Op {
    let sub = |x: &Expr| lower(x);
    match e {
        Expr::Call(x) => {
            let name = tokens(&x.func);
            if name == "u64 :: from" && x.args.len() == 1 {
                return op(x, "widen", vec![sub(&x.args[0])]);
            }
            assert!(
                matches!(&*x.func, Expr::Path(p) if p.path.get_ident().is_some()),
                "unsupported call at {:?}",
                x.span().start()
            );
            op(x, &format!("call:{name}"), x.args.iter().map(sub).collect())
        }
        Expr::MethodCall(x) if x.turbofish.is_none() => {
            let k = x.method.to_string();
            assert!(matches!(
                k.as_str(),
                "cmp" | "is_ge" | "is_gt" | "is_lt" | "is_le"
            ));
            let mut args = vec![sub(&x.receiver)];
            args.extend(x.args.iter().map(sub));
            op(x, &k, args)
        }
        Expr::Struct(_) => {
            let expected: Expr = syn::parse_quote!(Verdict::NoVerdict {
                why: format!(
                    "{} of {} trials did not run, a verdict allows at most one fifth",
                    counts.not_run, counts.trials
                ),
            });
            assert_eq!(
                tokens(e),
                tokens(&expected),
                "unexplained result constructor"
            );
            op(e, "tag:NoVerdict", vec![])
        }
        _ => panic!(
            "unexplained effect at {:?}: {}",
            e.span().start(),
            tokens(e)
        ),
    }
}

fn block(stmts: &[Stmt]) -> Op {
    match stmts {
        [Stmt::Expr(e, None)] => lower(e),
        [Stmt::Local(x), tail @ ..] => {
            let syn::Pat::Ident(p) = &x.pat else {
                panic!("binding")
            };
            assert!(
                p.mutability.is_none() && p.by_ref.is_none() && p.subpat.is_none(),
                "unsupported binding or write at {:?}",
                x.span().start()
            );
            let init = x.init.as_ref().unwrap();
            assert!(init.diverge.is_none());
            op(
                x,
                &format!("let:{}", p.ident),
                vec![lower(&init.expr), block(tail)],
            )
        }
        [Stmt::Expr(Expr::If(c), None), tail @ ..] if c.else_branch.is_none() => {
            let [Stmt::Expr(Expr::Return(r), Some(_))] = c.then_branch.stmts.as_slice() else {
                panic!("unsupported branch at {:?}", c.span().start())
            };
            conditional(c, lower(r.expr.as_ref().unwrap()), block(tail))
        }
        _ => panic!(
            "unexplained statement at {:?}",
            stmts.first().map(|s| s.span().start())
        ),
    }
}

type Env = BTreeMap<String, i128>;
#[derive(Serialize)]
pub struct Model {
    constants: BTreeMap<String, [i128; 2]>,
    functions: BTreeMap<String, (Vec<String>, Op)>,
    stop: Op,
}

fn split(src: &str) -> (&str, &str, &str, &str, &str) {
    let i = src.find("impl Verdict {").unwrap();
    let start = i + src[i..].find("\n}\n\n").unwrap() + 4;
    let (a, b) = src.split_at(start);
    let (body, rest) = b.split_once("/// `trials` trials").unwrap();
    let (pre, rest) = rest.split_once("if set.tasks.is_empty() || ").unwrap();
    let (stop, tail) = rest.split_once(" {\n            break;").unwrap();
    (a, body, pre, stop, tail)
}

fn threshold(c: syn::ItemConst) -> (String, [i128; 2]) {
    let Expr::Tuple(pair) = *c.expr else {
        panic!("ratio")
    };
    let ints = pair
        .elems
        .iter()
        .map(|e| tokens(e).parse().unwrap())
        .collect::<Vec<_>>();
    (c.ident.to_string(), ints.try_into().unwrap())
}

fn function(f: &syn::ItemFn) -> (Vec<String>, Op) {
    let mut args = Vec::new();
    for input in &f.sig.inputs {
        let syn::FnArg::Typed(a) = input else {
            panic!("receiver")
        };
        let syn::Pat::Ident(p) = &*a.pat else {
            panic!("pattern")
        };
        assert_eq!(tokens(p), p.ident.to_string());
        assert!(a.attrs.is_empty());
        args.push(p.ident.to_string());
    }
    assert!(f.attrs.iter().all(|a| a.path().is_ident("doc")));
    assert!(f.sig.generics.params.is_empty() && f.sig.unsafety.is_none());
    (args, block(&f.block.stmts))
}

fn checked_source(src: &str, original: &str) -> (String, String) {
    let (a, body, pre, stop, tail) = split(src);
    let (aa, _, pp, _, tt) = split(original);
    assert_eq!(
        (a, pre, tail),
        (aa, pp, tt),
        "unexplained caller or report change"
    );
    assert!(!body.contains('#') && !stop.contains('#'), "attributes");
    let prefix = "\n".repeat(a.lines().count());
    let skip = src.len() - tail.len() - " {\n            break;".len() - stop.len();
    let offset = "\n".repeat(src[..skip].matches('\n').count())
        + &" ".repeat(src[..skip].rsplit('\n').next().unwrap().len());
    (prefix + body, offset + stop)
}

impl Model {
    pub fn from(src: &str, original: &str) -> Self {
        let (body, stop) = checked_source(src, original);
        let mut functions = BTreeMap::new();
        for item in syn::parse_file(&body).unwrap().items {
            let Item::Fn(f) = item else {
                panic!("non-function")
            };
            assert!(functions
                .insert(f.sig.ident.to_string(), function(&f))
                .is_none());
        }
        let mut constants = BTreeMap::new();
        for item in syn::parse_file(src).unwrap().items {
            if let Item::Const(c) = item {
                if matches!(*c.ty, syn::Type::Tuple(_)) {
                    let (name, pair) = threshold(c);
                    constants.insert(name, pair);
                }
            }
        }
        let model = Self {
            functions,
            constants,
            stop: lower(&syn::parse_str(&stop).unwrap()),
        };
        for (_, code) in model.functions.values() {
            model.validate(code);
        }
        model.validate(&model.stop);
        model
    }

    fn validate(&self, x: &Op) {
        if let Some(name) = x.kind.strip_prefix("call:") {
            assert!(
                self.functions.contains_key(name),
                "unexplained call {name} at {:?}",
                x.at
            );
        }
        for arg in &x.args {
            self.validate(arg);
        }
    }

    fn invoke(&self, name: &str, values: &[&Op], env: &Env) -> i128 {
        let (params, body) = &self.functions[name];
        assert_eq!(params.len(), values.len());
        let mut frame = Env::new();
        for (param, val) in params.iter().zip(values) {
            if let Some(pair) = val
                .kind
                .strip_prefix("get:")
                .and_then(|k| self.constants.get(k))
            {
                frame.insert(format!("{param} . 0"), pair[0]);
                frame.insert(format!("{param} . 1"), pair[1]);
            } else {
                frame.insert(param.clone(), self.eval(val, env));
            }
        }
        self.eval(body, &frame)
    }

    fn eval(&self, x: &Op, env: &Env) -> i128 {
        let k = x.kind.as_str();
        let arg = |i: usize| self.eval(&x.args[i], env);
        if let Some(v) = k.strip_prefix("get:") {
            return env[v];
        }
        if let Some(v) = k.strip_prefix("int:") {
            return v.parse().unwrap();
        }
        if let Some(v) = k.strip_prefix("tag:") {
            return TAGS.iter().position(|&s| s == v).unwrap() as i128;
        }
        if let Some(name) = k.strip_prefix("let:") {
            let mut local = env.clone();
            local.insert(name.into(), arg(0));
            return self.eval(&x.args[1], &local);
        }
        if let Some(name) = k.strip_prefix("call:") {
            return self.invoke(name, &x.args.iter().collect::<Vec<_>>(), env);
        }
        self.apply(x, env)
    }

    fn apply(&self, x: &Op, env: &Env) -> i128 {
        let k = x.kind.as_str();
        let arg = |i: usize| self.eval(&x.args[i], env);
        let a = arg(0);
        match k {
            "if" => arg(if a != 0 { 1 } else { 2 }),
            "||" => i128::from(a != 0 || arg(1) != 0),
            "&&" => i128::from(a != 0 && arg(1) != 0),
            "widen" => u32::try_from(a).unwrap().into(),
            kind if kind.starts_with("is_") => ordering(kind, a),
            _ => binary(k, a, arg(1)),
        }
    }

    pub fn stop(&self, failed: u32, trials: u32) -> bool {
        let vars = [
            ("failed".into(), failed.into()),
            ("trials".into(), trials.into()),
        ];
        self.eval(&self.stop, &Env::from(vars)) != 0
    }

    pub fn verdict(&self, input: &[u32]) -> &'static str {
        let (args, body) = &self.functions["verdict"];
        let mut env = Env::new();
        for (field, n) in ["trials", "not_run", "first_passed", "passed"]
            .iter()
            .zip(input)
        {
            env.insert(format!("{} . {field}", args[0]), (*n).into());
        }
        env.insert(args[1].clone(), input[4].into());
        TAGS[self.eval(body, &env) as usize]
    }
}

const TAGS: [&str; 7] = [
    "NoVerdict",
    "GoodEnoughSoFar",
    "Undecided",
    "NotGoodEnough",
    "GoodEnoughDirect",
    "GoodEnoughWithRepair",
    "NotGoodEnoughAsIs",
];

fn binary(k: &str, a: i128, b: i128) -> i128 {
    match k {
        "*" => u64::try_from(a * b).unwrap().into(),
        "-" => u32::try_from(a - b).unwrap().into(),
        "cmp" => a.cmp(&b) as i128,
        ">" => (a > b).into(),
        ">=" => (a >= b).into(),
        "<" => (a < b).into(),
        "<=" => (a <= b).into(),
        "==" => (a == b).into(),
        "!=" => (a != b).into(),
        _ => panic!("unknown operator {k}"),
    }
}

fn ordering(kind: &str, a: i128) -> i128 {
    match kind {
        "is_gt" => (a > 0).into(),
        "is_ge" => (a >= 0).into(),
        "is_lt" => (a < 0).into(),
        "is_le" => (a <= 0).into(),
        _ => panic!("unsupported ordering"),
    }
}
