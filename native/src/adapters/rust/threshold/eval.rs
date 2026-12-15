use super::*;
use expr::{Op, Test};
use std::cmp::Ordering;

// Refined types survive immutable bindings. Restrict products to two
// widened words and subtraction to the proven Counts input invariant.
pub(super) fn binary(x: &syn::ExprBinary, a: Node, b: Node) -> Result<Node> {
    use syn::BinOp::*;
    use Ty::*;
    let at = x.op.span();
    let (op, ty) = match &x.op {
        Sub(_) if a.ty == Trials && b.ty == Missing => (Op::Sub, Word),
        Mul(_) if a.ty == Wide && b.ty == Wide => (Op::Mul, Product),
        And(_) | Or(_) => {
            a.require(Bool)?;
            b.require(Bool)?;
            (
                if matches!(x.op, And(_)) {
                    Op::And
                } else {
                    Op::Or
                },
                Bool,
            )
        }
        other => {
            let comparison = comparison(other, at)?;
            match (a.ty, b.ty) {
                (Literal, _) => b.require(Word)?,
                (_, Literal) => a.require(Word)?,
                (Product | Wide, _) => b.require(a.ty)?,
                _ => {
                    a.require(Word)?;
                    b.require(Word)?;
                }
            }
            (Op::Test(comparison), Bool)
        }
    };
    Ok(Node {
        at,
        ty,
        op,
        args: vec![a, b],
    })
}

fn comparison(other: &syn::BinOp, at: Span) -> Result<Test> {
    use syn::BinOp::*;
    Ok(match other {
        Lt(_) => Test::Lt,
        Le(_) => Test::Le,
        Gt(_) => Test::Gt,
        Ge(_) => Test::Ge,
        Eq(_) => Test::Eq,
        Ne(_) => Test::Ne,
        _ => return Err(gap(at, "unsupported operator or possible overflow")),
    })
}
#[derive(Clone, Copy)]
enum Value {
    Counts([u32; 4]),
    Pair([u32; 2]),
    Number(u64),
    Boolean(bool),
    Order(Ordering),
    Verdict(&'static str, Span),
}

type Frame = BTreeMap<String, Value>;

impl Test {
    fn on(&self, order: Ordering) -> Value {
        Value::Boolean(match self {
            Self::Lt => order.is_lt(),
            Self::Le => order.is_le(),
            Self::Eq => order.is_eq(),
            Self::Ne => order.is_ne(),
            Self::Ge => order.is_ge(),
            Self::Gt => order.is_gt(),
        })
    }
}

impl Model {
    pub fn verdict(&self, input: &[u32]) -> Result<&'static str> {
        self.verdict_at(input).map(|(tag, _)| tag)
    }

    pub(super) fn verdict_at(&self, input: &[u32]) -> Result<(&'static str, Span)> {
        let fun = &self.defs.functions["verdict"];
        let [t, n, first, passed, quick] = *input else {
            return Err(gap(fun.body.at, "expected five verdict arguments"));
        };
        if n > t || passed > t - n || first > passed || quick > 1 {
            return Err(gap(fun.body.at, "invalid verdict arguments"));
        }
        let env = Frame::from([
            (fun.params[0].clone(), Value::Counts([t, n, first, passed])),
            (fun.params[1].clone(), Value::Boolean(quick == 1)),
        ]);
        if let Value::Verdict(tag, at) = self.defs.eval(&fun.body, &env)? {
            return Ok((tag, at));
        }
        Err(gap(fun.body.at, "expected verdict"))
    }

    /// The reviewed history always has tasks. Evaluate the RHS of the stop guard.
    pub fn stop(&self, failed: u32, trials: u32) -> Result<bool> {
        if failed > trials {
            return Err(gap(self.stop.at, "invalid failure count"));
        }
        let env = Frame::from([
            ("failed".into(), Value::Number(failed.into())),
            ("trials".into(), Value::Number(trials.into())),
        ]);
        self.defs.boolean(&self.stop, &env)
    }
}
impl Definitions {
    fn boolean(&self, node: &Node, env: &Frame) -> Result<bool> {
        if let Value::Boolean(v) = self.eval(node, env)? {
            return Ok(v);
        }
        Err(gap(node.at, "expected bool"))
    }

    fn eval(&self, node: &Node, env: &Frame) -> Result<Value> {
        let arg = |i: usize| self.eval(&node.args[i], env);
        let cond = |i: usize| self.boolean(&node.args[i], env);
        match &node.op {
            Op::If => arg(if cond(0)? { 1 } else { 2 }),
            Op::And => Ok(Value::Boolean(cond(0)? && cond(1)?)),
            Op::Or => Ok(Value::Boolean(cond(0)? || cond(1)?)),
            Op::Let(k) => {
                let mut local = env.clone();
                local.insert(k.clone(), arg(0)?);
                self.eval(&node.args[1], &local)
            }
            Op::Call(name) => {
                let fun = &self.functions[name];
                let mut frame = Frame::new();
                for (i, param) in fun.params.iter().enumerate() {
                    frame.insert(param.clone(), arg(i)?);
                }
                self.eval(&fun.body, &frame)
            }
            _ => self.value(node, env),
        }
    }

    fn value(&self, node: &Node, env: &Frame) -> Result<Value> {
        let arg = |i: usize| self.eval(&node.args[i], env);
        match &node.op {
            Op::Get(k) => env
                .get(k)
                .copied()
                .or_else(|| self.constants.get(k).map(|p| Value::Pair(p.0)))
                .ok_or_else(|| gap(node.at, "missing value")),
            Op::Field(k, i) => {
                let v = match env[k] {
                    Value::Counts(a) => a[*i],
                    Value::Pair(a) => a[*i],
                    _ => return Err(gap(node.at, "expected counts or ratio")),
                };
                Ok(Value::Number(v.into()))
            }
            Op::Num(n) => Ok(Value::Number((*n).into())),
            Op::Verdict(tag) => Ok(Value::Verdict(tag, node.at)),
            Op::Widen => arg(0),
            Op::Is(test) => match arg(0)? {
                Value::Order(o) => Ok(test.on(o)),
                _ => Err(gap(node.at, "expected ordering")),
            },
            _ => arithmetic(node, arg(0)?, arg(1)?),
        }
    }
}

fn arithmetic(node: &Node, left: Value, right: Value) -> Result<Value> {
    let (Value::Number(a), Value::Number(b)) = (left, right) else {
        return Err(gap(node.at, "expected numbers"));
    };
    match &node.op {
        Op::Test(test) => Ok(test.on(a.cmp(&b))),
        Op::Compare => Ok(Value::Order(a.cmp(&b))),
        Op::Sub => a
            .checked_sub(b)
            .map(Value::Number)
            .ok_or_else(|| gap(node.at, "u32 underflow")),
        Op::Mul => a
            .checked_mul(b)
            .map(Value::Number)
            .ok_or_else(|| gap(node.at, "u64 overflow")),
        _ => Err(gap(node.at, "unexpected operation")),
    }
}
