//! Derive the reviewed integer decisions from one src/measure.rs snapshot.
//! Check caller invariants separately with effects::validate before comparison.
pub mod effects;
mod eval;
mod expr;
#[cfg(all(target_os = "linux", target_arch = "x86_64"))]
pub(crate) mod observer;
#[cfg(all(target_os = "linux", target_arch = "x86_64"))]
mod predict;
mod record;

use expr::{Node, Scope, Ty};
use proc_macro2::{Span, TokenStream};
use std::collections::BTreeMap;
use std::ops::Range;
use syn::{spanned::Spanned, Expr, Item, ItemFn, Stmt};

#[derive(Debug)]
pub struct Gap {
    pub line: usize,
    pub column: usize,
    pub reason: &'static str,
}

type Result<T> = std::result::Result<T, Gap>;

fn gap(at: Span, reason: &'static str) -> Gap {
    let pos = at.start();
    Gap {
        line: pos.line,
        column: pos.column + 1,
        reason,
    }
}

#[derive(Debug)]
struct Definitions {
    constants: BTreeMap<String, ([u32; 2], Span)>,
    functions: BTreeMap<String, Function>,
}

#[derive(Debug)]
pub struct Model {
    defs: Definitions,
    stop: Node,
    regions: [Range<usize>; 2],
}

#[derive(Debug)]
struct Function {
    params: Vec<String>,
    body: Node,
}

impl Model {
    /// Byte ranges of the modeled functions (including docs) and loop predicate.
    pub fn ranges(&self) -> [Range<usize>; 2] {
        self.regions.clone()
    }
}

// Compare only fixed syntax such as primitive types and the diagnostic.
fn tokens(at: Span) -> Result<String> {
    at.source_text()
        .and_then(|s| s.parse::<TokenStream>().ok())
        .map(|s| s.to_string())
        .ok_or_else(|| gap(at, "missing source text"))
}

fn plain(at: Span) -> Result<()> {
    if at
        .source_text()
        .is_some_and(|s| s.is_ascii() && !s.contains('#'))
    {
        Ok(())
    } else {
        Err(gap(at, "attributes or non-ASCII syntax"))
    }
}

fn number(e: &Expr) -> Result<u32> {
    if let Expr::Lit(x) = e {
        if let syn::Lit::Int(n) = &x.lit {
            if n.suffix().is_empty() {
                return n.base10_parse().map_err(|_| gap(n.span(), "u32 overflow"));
            }
        }
    }
    Err(gap(e.span(), "expected unsuffixed u32"))
}

fn ratio(item: &syn::ItemConst) -> Result<[u32; 2]> {
    plain(item.span())?;
    if tokens(item.ty.span())? != "(u32 , u32)" {
        return Err(gap(item.ty.span(), "unsupported threshold width"));
    }
    if let Expr::Tuple(pair) = &*item.expr {
        if pair.elems.len() == 2 {
            return Ok([number(&pair.elems[0])?, number(&pair.elems[1])?]);
        }
    }
    Err(gap(item.expr.span(), "expected two threshold integers"))
}

fn name(pat: &syn::Pat) -> Result<String> {
    if let syn::Pat::Ident(p) = pat {
        if p.by_ref.is_none() && p.mutability.is_none() && p.subpat.is_none() {
            return Ok(p.ident.to_string());
        }
    }
    Err(gap(pat.span(), "unsupported binding"))
}

fn signature(f: &ItemFn) -> Result<(&'static [Ty], Ty)> {
    use Ty::*;
    let s = &f.sig;
    let unsupported = [
        s.constness.is_some(),
        s.asyncness.is_some(),
        s.unsafety.is_some(),
        s.abi.is_some(),
        s.variadic.is_some(),
        !s.generics.params.is_empty(),
        s.generics.where_clause.is_some(),
    ];
    if unsupported.contains(&true) {
        return Err(gap(s.span(), "unsupported function signature"));
    }
    match (s.ident == "verdict", tokens(s.output.span())?.as_str()) {
        (true, "-> Verdict") => Ok((&[Counts, Bool], Tag)),
        (false, "-> bool") => Ok((&[Word, Word, Pair], Bool)),
        (false, "-> std :: cmp :: Ordering") => Ok((&[Word, Word, Pair], Order)),
        _ => Err(gap(s.output.span(), "unsupported result type")),
    }
}

fn function(f: &ItemFn, model: &Definitions) -> Result<Function> {
    plain(f.span())?;
    let (types, output) = signature(f)?;
    let mut scope = Scope::new(model, output == Ty::Tag);
    let mut params = vec![];
    if f.sig.inputs.len() != types.len() {
        return Err(gap(f.sig.span(), "wrong parameter count"));
    }
    for (arg, &ty) in f.sig.inputs.iter().zip(types) {
        let syn::FnArg::Typed(a) = arg else {
            return Err(gap(arg.span(), "unexpected receiver"));
        };
        let actual = match tokens(a.ty.span())?.as_str() {
            "& Counts" => Ty::Counts,
            "bool" => Ty::Bool,
            "u32" => Ty::Word,
            "(u32 , u32)" => Ty::Pair,
            _ => return Err(gap(a.ty.span(), "unsupported parameter width or type")),
        };
        if actual != ty {
            return Err(gap(a.ty.span(), "wrong parameter type"));
        }
        let param = name(&a.pat)?;
        scope.bind(&param, ty, a.span())?;
        params.push(param);
    }
    let body = scope.block(&f.block.stmts, f.block.span())?;
    body.require(output)?;
    Ok(Function { params, body })
}

fn stop_condition(f: &ItemFn) -> Result<&Expr> {
    let [_, _, Stmt::Expr(Expr::ForLoop(step), None), ..] = &f.block.stmts[..] else {
        return Err(gap(f.block.span(), "expected trial loop"));
    };
    let Some(Stmt::Expr(Expr::If(test), None)) = step.body.stmts.first() else {
        return Err(gap(step.body.span(), "expected stop test"));
    };
    plain(test.span())?;
    if tokens(test.then_branch.span())? != "{ break ; }" {
        return Err(gap(
            test.then_branch
                .stmts
                .first()
                .map_or(test.then_branch.span(), Spanned::span),
            "expected loop break",
        ));
    }
    if let Expr::Binary(x) = &*test.cond {
        if matches!(x.op, syn::BinOp::Or(_))
            && tokens(x.left.span())? == "set . tasks . is_empty ()"
            && test.else_branch.is_none()
        {
            return Ok(&x.right);
        }
    }
    Err(gap(test.span(), "unsupported early stop"))
}

fn boundaries(file: &syn::File) -> Result<(Range<usize>, &Expr)> {
    let mut start = None;
    let mut caller = None;
    for (i, item) in file.items.iter().enumerate() {
        match item {
            Item::Impl(v) if tokens(v.self_ty.span())? == "Verdict" => {
                if start.replace(i + 1).is_some() {
                    return Err(gap(v.span(), "ambiguous Verdict boundary"));
                }
            }
            Item::Fn(f) if f.sig.ident == "measure" => {
                if caller.is_some() {
                    return Err(gap(f.span(), "ambiguous caller"));
                }
                caller = Some((i, f));
            }
            _ => {}
        }
    }
    let (end, f) = caller.ok_or_else(|| gap(file.span(), "missing measure"))?;
    let first = start
        .filter(|&i| i < end)
        .ok_or_else(|| gap(f.span(), "missing decisions"))?;
    Ok((first..end, stop_condition(f)?))
}

pub fn derive(src: &str) -> Result<Model> {
    let file = syn::parse_str::<syn::File>(src).map_err(|e| gap(e.span(), "Rust syntax"))?;
    let (items, test) = boundaries(&file)?;
    let regions = [
        file.items[items.start].span().byte_range().start
            ..file.items[items.end - 1].span().byte_range().end,
        test.span().byte_range(),
    ];
    let mut constants = BTreeMap::new();
    for item in &file.items {
        if let Item::Const(c) = item {
            if !matches!(*c.ty, syn::Type::Tuple(_)) {
                continue;
            }
            if constants
                .insert(c.ident.to_string(), (ratio(c)?, c.span()))
                .is_some()
            {
                return Err(gap(c.span(), "duplicate constant"));
            }
        }
    }
    let mut defs = Definitions {
        constants,
        functions: BTreeMap::new(),
    };
    for item in &file.items[items] {
        let Item::Fn(fun) = item else {
            return Err(gap(item.span(), "expected threshold function"));
        };
        let name = fun.sig.ident.to_string();
        let body = function(fun, &defs)?;
        if defs.constants.contains_key(&name) || defs.functions.insert(name, body).is_some() {
            return Err(gap(fun.sig.ident.span(), "ambiguous function"));
        }
    }
    if !defs.functions.contains_key("verdict") {
        return Err(gap(test.span(), "missing verdict"));
    }
    let mut scope = Scope::new(&defs, true);
    for name in ["failed", "trials"] {
        scope.bind(name, Ty::Word, test.span())?;
    }
    let stop = scope.lower(test)?;
    stop.require(Ty::Bool)?;
    Ok(Model {
        defs,
        stop,
        regions,
    })
}
