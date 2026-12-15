use super::*;
use Ty::*;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(super) enum Ty {
    Counts,
    Pair,
    Word,
    Literal,
    Trials,
    Missing,
    Wide,
    Product,
    Bool,
    Order,
    Tag,
}

#[derive(Debug)]
pub(super) enum Op {
    Get(String),
    Field(String, usize),
    Num(u32),
    Verdict(&'static str),
    Let(String),
    If,
    And,
    Or,
    Sub,
    Mul,
    Widen,
    Compare,
    Test(Test),
    Is(Test),
    Call(String),
}

#[derive(Debug)]
pub(super) enum Test {
    Lt,
    Le,
    Eq,
    Ne,
    Ge,
    Gt,
}

#[derive(Debug)]
pub(super) struct Node {
    pub at: Span,
    pub ty: Ty,
    pub op: Op,
    pub args: Vec<Node>,
}

impl Node {
    pub fn require(&self, ty: Ty) -> Result<()> {
        if self.ty == ty || (ty == Word && matches!(self.ty, Trials | Missing)) {
            Ok(())
        } else {
            Err(gap(self.at, "operand or return type mismatch"))
        }
    }
}

#[derive(Clone)]
pub(super) struct Scope<'a> {
    model: &'a Definitions,
    calls: bool,
    vars: BTreeMap<String, Ty>,
}

fn tag(name: &str) -> Option<&'static str> {
    [
        "GoodEnoughSoFar",
        "Undecided",
        "NotGoodEnough",
        "GoodEnoughDirect",
        "GoodEnoughWithRepair",
        "NotGoodEnoughAsIs",
    ]
    .into_iter()
    .find(|t| name == format!("Verdict :: {t}"))
}

fn method(name: &str, at: Span) -> Result<Test> {
    match name {
        "is_gt" => Ok(Test::Gt),
        "is_ge" => Ok(Test::Ge),
        "is_lt" => Ok(Test::Lt),
        "is_le" => Ok(Test::Le),
        _ => Err(gap(at, "unsupported ordering method")),
    }
}

impl<'a> Scope<'a> {
    pub fn new(model: &'a Definitions, calls: bool) -> Self {
        Self {
            model,
            calls,
            vars: BTreeMap::new(),
        }
    }

    pub fn bind(&mut self, name: &str, ty: Ty, at: Span) -> Result<()> {
        if self.model.constants.contains_key(name)
            || self.model.functions.contains_key(name)
            || self.vars.insert(name.to_owned(), ty).is_some()
        {
            return Err(gap(at, "ambiguous binding"));
        }
        Ok(())
    }

    fn path(&self, at: Span) -> Result<Node> {
        let name = tokens(at)?;
        let (ty, op) = if let Some(&ty) = self.vars.get(&name) {
            (ty, Op::Get(name))
        } else if self.model.constants.contains_key(&name) {
            (Pair, Op::Get(name))
        } else if let Some(label) = tag(&name) {
            (Tag, Op::Verdict(label))
        } else {
            return Err(gap(at, "unresolved value"));
        };
        Ok(Node {
            at,
            ty,
            op,
            args: vec![],
        })
    }

    fn field(&self, x: &syn::ExprField) -> Result<Node> {
        let name = tokens(x.base.span())?;
        let names: &[&str] = match self.vars.get(&name) {
            Some(Counts) => &["trials", "not_run", "first_passed", "passed"],
            Some(Pair) => &["0", "1"],
            _ => return Err(gap(x.base.span(), "unknown field receiver")),
        };
        let field = tokens(x.member.span())?;
        let index = names
            .iter()
            .position(|&s| s == field)
            .ok_or_else(|| gap(x.member.span(), "unknown field"))?;
        let ty = match field.as_str() {
            "trials" => Trials,
            "not_run" => Missing,
            _ => Word,
        };
        Ok(Node {
            at: x.span(),
            ty,
            op: Op::Field(name, index),
            args: vec![],
        })
    }

    fn call(&self, x: &syn::ExprCall) -> Result<Node> {
        let at = x.span();
        let name = tokens(x.func.span())?;
        let mut args = vec![];
        for arg in &x.args {
            args.push(self.lower(arg)?);
        }
        if name == "u64 :: from" && args.len() == 1 {
            args[0].require(Word)?;
            return Ok(Node {
                at,
                ty: Wide,
                op: Op::Widen,
                args,
            });
        }
        let fun = self
            .model
            .functions
            .get(&name)
            .filter(|f| self.calls && f.params.len() == 3 && args.len() == 3)
            .ok_or_else(|| gap(at, "unsupported helper call or arity"))?;
        for (arg, ty) in args.iter().zip([Word, Word, Pair]) {
            arg.require(ty)?;
        }
        Ok(Node {
            at,
            ty: fun.body.ty,
            op: Op::Call(name),
            args,
        })
    }

    fn method(&self, x: &syn::ExprMethodCall) -> Result<Node> {
        let at = x.span();
        let r = self.lower(&x.receiver)?;
        if x.turbofish.is_none() && x.args.is_empty() {
            let test = method(&x.method.to_string(), x.method.span())?;
            r.require(Order)?;
            return Ok(Node {
                at,
                ty: Bool,
                op: Op::Is(test),
                args: vec![r],
            });
        }
        if x.method == "cmp" && x.turbofish.is_none() && x.args.len() == 1 {
            if let Expr::Reference(arg) = &x.args[0] {
                if arg.mutability.is_none() {
                    let b = self.lower(&arg.expr)?;
                    r.require(Product)?;
                    b.require(Product)?;
                    return Ok(Node {
                        at,
                        ty: Order,
                        op: Op::Compare,
                        args: vec![r, b],
                    });
                }
            }
        }
        Err(gap(at, "unsupported method or comparison"))
    }

    fn branch(&self, x: &syn::ExprIf, yes: Node, no: Node) -> Result<Node> {
        let cond = self.lower(&x.cond)?;
        cond.require(Bool)?;
        no.require(yes.ty)?;
        Ok(Node {
            at: x.span(),
            ty: yes.ty,
            op: Op::If,
            args: vec![cond, yes, no],
        })
    }

    fn one(&self, b: &syn::Block) -> Result<Node> {
        if let [Stmt::Expr(e, None)] = b.stmts.as_slice() {
            return self.lower(e);
        }
        Err(gap(b.span(), "expected one branch expression"))
    }

    pub fn lower(&self, e: &Expr) -> Result<Node> {
        let at = e.span();
        match e {
            Expr::Call(x) => self.call(x),
            Expr::MethodCall(x) => self.method(x),
            Expr::Binary(x) => super::eval::binary(x, self.lower(&x.left)?, self.lower(&x.right)?),
            Expr::Paren(x) => self.lower(&x.expr),
            Expr::Block(x) if x.label.is_none() => self.one(&x.block),
            Expr::If(x) => {
                let (_, tail) = x
                    .else_branch
                    .as_ref()
                    .ok_or_else(|| gap(at, "missing else"))?;
                self.branch(x, self.one(&x.then_branch)?, self.lower(tail)?)
            }
            _ => self.leaf(e),
        }
    }

    fn leaf(&self, e: &Expr) -> Result<Node> {
        let at = e.span();
        match e {
            Expr::Path(_) => self.path(at),
            Expr::Field(x) => self.field(x),
            Expr::Lit(_) => Ok(Node {
                at,
                ty: Literal,
                op: Op::Num(number(e)?),
                args: vec![],
            }),
            Expr::Struct(_)
                if self.vars.get("counts") == Some(&Counts)
                    && tokens(at)?
                        == r#"Verdict :: NoVerdict { why : format ! ("{} of {} trials did not run, a verdict allows at most one fifth" , counts . not_run , counts . trials) , }"# =>
            {
                Ok(Node {
                    at,
                    ty: Tag,
                    op: Op::Verdict("NoVerdict"),
                    args: vec![],
                })
            }
            _ => Err(gap(at, "unmodeled expression or effect")),
        }
    }

    pub fn block(&mut self, stmts: &[Stmt], at: Span) -> Result<Node> {
        match stmts {
            [Stmt::Expr(e, None)] => self.lower(e),
            [Stmt::Local(x), tail @ ..] => {
                let id = name(&x.pat)?;
                let init = x
                    .init
                    .as_ref()
                    .filter(|i| i.diverge.is_none())
                    .ok_or_else(|| gap(x.span(), "expected initializer"))?;
                let value = self.lower(&init.expr)?;
                if value.ty == Tag {
                    return Err(gap(x.span(), "verdict must be returned directly"));
                }
                self.bind(&id, value.ty, x.span())?;
                let rest = self.block(tail, x.span())?;
                Ok(Node {
                    at: x.span(),
                    ty: rest.ty,
                    op: Op::Let(id),
                    args: vec![value, rest],
                })
            }
            [Stmt::Expr(Expr::If(x), None), tail @ ..] if x.else_branch.is_none() => {
                if let [Stmt::Expr(Expr::Return(r), Some(_))] = &x.then_branch.stmts[..] {
                    if let Some(result) = &r.expr {
                        let yes = self.lower(result)?;
                        let no = self.clone().block(tail, x.span())?;
                        return self.branch(x, yes, no);
                    }
                }
                Err(gap(x.span(), "expected single early return"))
            }
            _ => Err(gap(
                stmts.first().map_or(at, Spanned::span),
                "unmodeled statement or effect",
            )),
        }
    }
}
