// SG5. Only the stop predicate is derived. The surrounding transition model is SG4.
use std::fs;
use syn::{parse_quote, visit::Visit, Expr, Item, ItemFn};

#[derive(Default)]
struct Guards(Vec<Expr>);
impl<'ast> Visit<'ast> for Guards {
    fn visit_expr_if(&mut self, node: &'ast syn::ExprIf) {
        if let Expr::Binary(b) = node.cond.as_ref() {
            if matches!(b.op, syn::BinOp::Or(_)) && *b.left == parse_quote!(set.tasks.is_empty()) {
                let body: syn::Block = parse_quote!({
                    break;
                });
                assert_eq!(node.then_branch, body);
                assert!(node.else_branch.is_none());
                self.0.push((*b.right).clone());
            }
        }
        syn::visit::visit_expr_if(self, node);
    }
}
fn number(e: &Expr) -> Option<u32> {
    let Expr::Lit(x) = e else { return None };
    let syn::Lit::Int(i) = &x.lit else {
        return None;
    };
    i.base10_parse().ok()
}
fn lower(source: &str, counter: &str) -> Option<String> {
    let file = syn::parse_file(source).ok()?;
    let mut guards = Guards::default();
    let mut share = None;
    let mut exact = false;
    for item in file.items {
        match item {
            Item::Fn(f) if f.sig.ident == "measure" => guards.visit_item_fn(&f),
            Item::Fn(f) if f.sig.ident == "above" => {
                let expected: ItemFn = parse_quote! {
                    fn above(part:u32,whole:u32,share:(u32,u32))->bool {
                        u64::from(part)*u64::from(share.1)>u64::from(whole)*u64::from(share.0)
                    }
                };
                exact = f.sig == expected.sig && f.block == expected.block;
            }
            Item::Const(c) if c.ident == "NOT_RUN_AT_MOST" => {
                let Expr::Tuple(pair) = *c.expr else {
                    return None;
                };
                if pair.elems.len() != 2 {
                    return None;
                }
                share = Some((number(&pair.elems[0])?, number(&pair.elems[1])?));
            }
            _ => {}
        }
    }
    let [guard] = guards.0.as_slice() else {
        return None;
    };
    let expected: syn::Expr = syn::parse_str(counter).ok()?;
    match guard {
        Expr::Call(call)
            if exact
                && *call.func == parse_quote!(above)
                && call.args.len() == 3
                && call.args[0] == expected
                && call.args[1] == parse_quote!(trials)
                && call.args[2] == parse_quote!(NOT_RUN_AT_MOST) =>
        {
            let (a, b) = share?;
            Some(format!("(not (> (* {b} MISS) (* n {a})))"))
        }
        Expr::Binary(b) if matches!(b.op, syn::BinOp::Gt(_)) && *b.left == expected => {
            let Expr::MethodCall(m) = b.right.as_ref() else {
                return None;
            };
            if m.method != "div_ceil" || *m.receiver != parse_quote!(trials) || m.args.len() != 1 {
                return None;
            }
            let d = number(&m.args[0])?;
            Some(format!(
                "(not (> MISS (div (+ n {}) {d})))",
                d.checked_sub(1)?
            ))
        }
        _ => None,
    }
}
fn main() {
    let mut guards = vec![];
    for (path, counter) in [
        ("original/measure.rs", "failed"),
        ("candidate.rs", "observed.not_run"),
        ("round.rs", "observed.not_run"),
    ] {
        let source = fs::read_to_string(path).unwrap();
        let term = lower(&source, counter).unwrap();
        println!("{path} {term}");
        guards.push(term);
        let invalid = source
            .replace("above(", "unsupported(")
            .replace("div_ceil(", "unsupported(");
        assert!(lower(&invalid, counter).is_none());
        if source.contains("above(observed.not_run") {
            assert!(lower(
                &source.replace("* u64::from(share.1) >", "* u64::from(share.1) >="),
                counter
            )
            .is_none());
        }
    }
    fs::write("guards.txt", guards.join("\n")).unwrap();
}
