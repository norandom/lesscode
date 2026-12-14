use serde_json::Value;
use std::{env, fs};

fn width(node: &Value) -> Result<u32, String> {
    match node["type"]["qualType"].as_str() {
        Some("unsigned long") => Ok(64),
        Some("unsigned int" | "int") => Ok(32),
        Some("unsigned short") => Ok(16),
        other => Err(format!("unsupported type {other:?}")),
    }
}

fn resize(value: String, from: u32, to: u32) -> String {
    use std::cmp::Ordering::*;
    match from.cmp(&to) {
        Equal => value,
        Less => format!("((_ zero_extend {}) {value})", to - from),
        Greater => format!("((_ extract {} 0) {value})", to - 1),
    }
}

fn lower(node: &Value) -> Result<String, String> {
    let child = &node["inner"];
    let kind = node["kind"].as_str().ok_or("missing node kind")?;
    let bits = width(node)?;
    match kind {
        "ParenExpr" => lower(&child[0]),
        "DeclRefExpr"
            if node["referencedDecl"]["name"] == "hold"
                && node["referencedDecl"]["kind"] == "VarDecl"
                && bits == 64 =>
        {
            Ok("x".into())
        }
        "IntegerLiteral" if node["type"]["qualType"] == "int" => {
            let value = node["value"]
                .as_str()
                .ok_or("literal")?
                .parse::<u32>()
                .map_err(|e| e.to_string())?;
            if value > i32::MAX as u32 {
                return Err("unsupported signed literal".into());
            }
            Ok(format!("(_ bv{value} {bits})"))
        }
        "ImplicitCastExpr" | "CStyleCastExpr"
            if matches!(
                node["castKind"].as_str(),
                Some("LValueToRValue" | "IntegralCast")
            ) =>
        {
            if child[0]["type"]["qualType"] == "int" && child[0]["kind"] != "IntegerLiteral" {
                return Err("unsupported signed conversion".into());
            }
            Ok(resize(lower(&child[0])?, width(&child[0])?, bits))
        }
        "BinaryOperator" if node["type"]["qualType"] == "unsigned long" => {
            let op = match node["opcode"].as_str() {
                Some("+") => "bvadd",
                Some("&") => "bvand",
                Some("<<" | ">>") => {
                    let amount = child[1]["value"]
                        .as_str()
                        .and_then(|v| v.parse::<u32>().ok());
                    if child[1]["kind"] != "IntegerLiteral" || !amount.is_some_and(|n| n < bits) {
                        return Err("unsupported shift".into());
                    }
                    if node["opcode"] == "<<" {
                        "bvshl"
                    } else {
                        "bvlshr"
                    }
                }
                _ => return Err("unsupported operator".into()),
            };
            if width(&child[0])? != bits {
                return Err("unexpected left operand width".into());
            }
            Ok(format!(
                "({op} {} {})",
                lower(&child[0])?,
                resize(lower(&child[1])?, width(&child[1])?, bits)
            ))
        }
        "CallExpr"
            if bits == 32
                && child[0]["inner"][0]["referencedDecl"]["name"] == "__builtin_bswap32"
                && width(&child[1])? == 32 =>
        {
            let v = lower(&child[1])?;
            Ok(format!("(let ((y {v})) (concat ((_ extract 7 0) y) ((_ extract 15 8) y) ((_ extract 23 16) y) ((_ extract 31 24) y)))"))
        }
        _ => Err(format!("unsupported node {kind}")),
    }
}

fn find<'a>(node: &'a Value, offset: usize, hits: &mut Vec<&'a Value>) {
    if ["begin", "end"]
        .iter()
        .all(|side| node["range"][side]["expansionLoc"]["offset"].as_u64() == Some(offset as u64))
    {
        hits.push(node);
    } else if let Some(children) = node["inner"].as_array() {
        for c in children {
            find(c, offset, hits);
        }
    }
}

fn run() -> Result<(), String> {
    let args: Vec<_> = env::args().skip(1).collect();
    let ast: Value = serde_json::from_slice(&fs::read(&args[0]).map_err(|e| e.to_string())?)
        .map_err(|e| e.to_string())?;
    let source = fs::read_to_string(&args[1]).map_err(|e| e.to_string())?;
    let definitions: Vec<_> = ast["inner"]
        .as_array()
        .ok_or("translation unit")?
        .iter()
        .filter(|n| {
            n["kind"] == "FunctionDecl"
                && n["name"] == "inflate"
                && n["inner"]
                    .as_array()
                    .is_some_and(|children| children.iter().any(|c| c["kind"] == "CompoundStmt"))
        })
        .collect();
    let [function] = definitions.as_slice() else {
        return Err("unbound inflate definition".into());
    };
    let mut expressions = Vec::new();
    for (offset, _) in source.match_indices("ZSWAP32(hold") {
        let mut hits = Vec::new();
        find(function, offset, &mut hits);
        let [root] = hits.as_slice() else {
            return Err("ambiguous or missing expansion".into());
        };
        let begin = &root["range"]["begin"];
        if !begin["spellingLoc"]["file"]
            .as_str()
            .is_some_and(|p| p.ends_with("zutil.h"))
        {
            return Err("unbound macro spelling".into());
        }
        eprintln!("{}", root["range"]);
        expressions.push(lower(root)?);
    }
    if expressions.len() != 2 || expressions[0] != expressions[1] {
        return Err("caller formulas differ or missing".into());
    }
    println!("(define-fun {} ((x U)) U {})", args[2], expressions[0]);
    Ok(())
}

fn main() -> Result<(), String> {
    run()
}
