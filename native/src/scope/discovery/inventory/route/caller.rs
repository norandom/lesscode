//! A single reviewed call, its enclosing test and direct constructor.
use super::*;

pub(super) fn call(
    tree: &SgRoot,
    path: &str,
    l: &str,
    line: usize,
    op: &str,
    r: &mut Route,
) -> R<String> {
    let arms: Vec<_> = nodes(tree, &["call", "call_expression", "method_invocation"])
        .into_iter()
        .filter_map(|n| {
            if position(&n).0 != line {
                return None;
            }
            let head = if l == "java" {
                format!("{}.{}", n.field("object")?.text(), name(&n))
            } else {
                n.field("function")?.text().into_owned()
            };
            let (obj, m) = head.split_once('.')?;
            (m == op && obj.chars().all(|c| c.is_alphanumeric() || c == '_'))
                .then(|| (n, obj.to_string()))
        })
        .collect();
    let (n, obj) = one(arms, "direct call")?;
    let frames: Vec<_> = ancestors(&n)
        .into_iter()
        .filter(|v| {
            matches!(
                v.kind().as_ref(),
                "function_definition"
                    | "function_item"
                    | "arrow_function"
                    | "method_declaration"
                    | "function_expression"
            )
        })
        .collect();
    r.entry = entry(frames.first().ok_or("no test frame")?);
    let frame = if l == "typescript" {
        frames.last()
    } else {
        frames.first()
    }
    .ok_or("no test frame")?;
    let (assign, rhs) = assignment(frame, n.range().start, &obj, l)?;
    let ctor = constructor(path, assign, &rhs, l)?;
    r.owner = ctor.rsplit('.').next().ok_or("missing class")?.to_owned();
    r.assignment = assign;
    r.rhs = rhs;
    r.receiver = obj;
    Ok(ctor)
}
fn assignment(frame: &SgNode, offset: usize, obj: &str, l: &str) -> R<(usize, String)> {
    let mut choices = vec![];
    for a in walk(frame) {
        if a.range().start >= offset
            || !matches!(
                a.kind().as_ref(),
                "assignment" | "assignment_expression" | "variable_declarator" | "let_declaration"
            )
        {
            continue;
        }
        let t = a.text();
        let Some((left, right)) = t.trim_end_matches(';').split_once('=') else {
            continue;
        };
        if left.trim().trim_start_matches("let mut ") != obj {
            continue;
        }
        if l == "typescript" {
            fail(
                ancestors(&a)
                    .iter()
                    .any(|p| p.kind() == "call_expression" && p.text().starts_with("beforeEach(")),
                "unverified hook",
            )?
        }
        choices.push((position(&a).0, right.trim().to_string()));
    }
    one(choices, "reaching assignment")
}
fn constructor(path: &str, assign: usize, rhs: &str, lang: &str) -> R<String> {
    let bad = || format!("{path}:{assign}: indirect or competing constructors: {rhs}");
    let (head, args) = rhs.split_once('(').ok_or_else(bad)?;
    if !args.ends_with(')') || args.contains('(') {
        return Err(bad());
    }
    let ctor = match lang {
        "python" => head,
        "rust" => head
            .strip_suffix("::new")
            .ok_or_else(bad)?
            .split("::<")
            .next()
            .ok_or_else(bad)?,
        _ => head
            .strip_prefix("new ")
            .ok_or_else(bad)?
            .trim_end_matches("<>"),
    };
    let parts = if matches!(lang, "typescript" | "python") {
        2
    } else {
        1
    };
    if ctor.split('.').count() != parts
        || ctor
            .split('.')
            .any(|p| p.is_empty() || !p.chars().all(|c| c.is_alphanumeric() || c == '_'))
    {
        return Err(bad());
    }
    Ok(ctor.to_owned())
}

/// Match a declared test name or a literal test/it title. A computed title
/// can still be inspected in discovery but cannot anchor a reviewed run.
fn entry(frame: &SgNode) -> Option<String> {
    if let Some(id) = frame.field("name") {
        if !matches!(
            frame.kind().as_ref(),
            "function_expression" | "arrow_function"
        ) {
            return Some(id.text().into_owned());
        }
    }
    let args = frame.parent()?;
    let call = args.parent()?;
    if args.kind() != "arguments"
        || call.kind() != "call_expression"
        || !matches!(call.field("function")?.text().as_ref(), "it" | "test")
    {
        return None;
    }
    let mut items = args.children().filter(|n| n.is_named());
    let title = items.next()?;
    if title.kind() != "string" || items.next()?.range() != frame.range() || items.next().is_some()
    {
        return None;
    }
    let value = title.text();
    let label = value.get(1..value.len().checked_sub(1)?)?;
    (!label.is_empty() && !label.contains('\\')).then(|| label.to_owned())
}
