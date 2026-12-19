//! Trace a direct, reviewed test call to its receiver and source population.
//! Candidate identifiers are leads for review, never proof of execution.
mod caller;
mod providers;
#[cfg(test)]
mod tests;

use super::Component;
use crate::adapters::driver::tree::{ancestors, parse_clean, position, walk, SgNode, SgRoot};
use serde::Serialize;
use std::collections::{BTreeMap as Map, BTreeSet as Set};

const MAX_FILES: usize = 256;
const MAX_EDGES: usize = 4096;
const HELPER_DEPTH: usize = 2;
type Helper = (String, usize, String, String, Set<String>);
type Files = Map<String, Component>;
type R<T> = Result<T, String>;
#[derive(Default, Serialize, Debug)]
pub struct Route {
    pub sources: Set<String>,
    pub tests: Set<String>,
    pub entry: Option<String>,
    edges: Set<(String, String)>,
    external: Set<String>,
    owner: String,
    assignment: usize,
    rhs: String,
    receiver: String,
    provider: String,
    declaration: usize,
    candidates: Vec<(String, usize, String, String)>,
    helpers: Vec<Helper>,
    ids: Set<String>,
}
fn fail(ok: bool, msg: &str) -> R<()> {
    if ok {
        Ok(())
    } else {
        Err(msg.into())
    }
}
fn one<T>(mut v: Vec<T>, why: &str) -> R<T> {
    if v.len() != 1 {
        return Err(format!("{why}: {} candidates", v.len()));
    }
    v.pop().ok_or_else(|| why.into())
}
fn text<'a>(f: &'a Files, p: &str) -> R<&'a str> {
    std::str::from_utf8(&f.get(p).ok_or_else(|| format!("missing {p}"))?.bytes)
        .map_err(|e| e.to_string())
}
fn parse(f: &Files, p: &str, l: &str) -> R<SgRoot> {
    let t = text(f, p)?;

    fail(f[p].language == Some(l), "language mismatch")?;
    parse_clean(p, t, l)
}
fn nodes<'a>(tree: &'a SgRoot, kinds: &[&str]) -> Vec<SgNode<'a>> {
    walk(&tree.root())
        .into_iter()
        .filter(|n| kinds.contains(&n.kind().as_ref()))
        .collect()
}
fn name(n: &SgNode) -> String {
    n.field("name")
        .map(|v| v.text().into_owned())
        .unwrap_or_default()
}
fn ids(n: &SgNode) -> Set<String> {
    walk(n)
        .into_iter()
        .filter(|x| x.kind().ends_with("identifier"))
        .map(|x| x.text().into_owned())
        .collect()
}
fn owner(n: &SgNode) -> String {
    for p in ancestors(n) {
        match p.kind().as_ref() {
            "class_body"
                if p.parent()
                    .is_some_and(|x| x.kind() == "object_creation_expression") =>
            {
                return "<anonymous>".into()
            }
            "impl_item" => {
                if p.field("trait").is_some() {
                    return "<trait>".into();
                }
                return p
                    .field("type")
                    .map(|x| x.text().split('<').next().unwrap_or_default().to_string())
                    .unwrap_or_default();
            }
            "class_definition" | "class_declaration" | "class" => return name(&p),
            _ => (),
        }
    }
    String::new()
}
fn statements(t: &SgRoot, k: &str) -> Vec<String> {
    nodes(t, &[k])
        .iter()
        .map(|n| n.text().into_owned())
        .collect()
}
pub fn discover(
    inv: &super::Inventory,
    lang: &str,
    caller: &str,
    line: usize,
    file: &str,
    op: &str,
) -> R<serde_json::Value> {
    let route = derive(&inv.files, lang, caller, line, file, op)?;
    let scope = super::selection::scope_digest(&inv.snapshot, lang, &route.sources);
    Ok(
        serde_json::json!({"snapshot":inv.snapshot,"root":inv.root,"exclusions":inv.exclusions,"limits":inv.limits,"caller_limits":{"files":MAX_FILES,"edges":MAX_EDGES,"helper_depth":HELPER_DEPTH},"caller":caller,"call_line":line,"scope":scope,"route":route}),
    )
}
pub fn derive(f: &Files, l: &str, test: &str, line: usize, file: &str, op: &str) -> R<Route> {
    let t = parse(f, test, l)?;
    let mut r = Route::default();
    let ctor = caller::call(&t, test, l, line, op, &mut r)?;
    r.tests.insert(test.into());
    r.provider = match l {
        "python" => r.python(f, test, &t, &ctor)?,
        "javascript" | "typescript" => r.scripts(f, test, l, &ctor)?,
        "java" => r.java(f, test, &t)?,
        "rust" => r.rust(f, test, &t)?,
        _ => return Err("unsupported".into()),
    };
    fail(
        file == r.provider && r.sources.is_disjoint(&r.tests),
        "wrong provider",
    )?;
    r.locate(f, l, file, op)?;
    Ok(r)
}
impl Route {
    fn locate(&mut self, f: &Files, l: &str, file: &str, op: &str) -> R<()> {
        let r = self;
        let mut decl = vec![];
        let mut pool = vec![];
        for p in &r.sources {
            if let Some(reason) = f.get(p).and_then(|component| component.conflict.as_ref()) {
                return Err(format!("{p}: {reason}"));
            }
            let unit = parse(f, p, l)?;
            for n in nodes(
                &unit,
                &[
                    "function_item",
                    "function_definition",
                    "method_definition",
                    "method_declaration",
                    "struct_item",
                    "class_declaration",
                    "interface_declaration",
                ],
            ) {
                let at = position(&n).0;
                let label = name(&n);
                let parent = owner(&n);
                if label == op {
                    r.candidates
                        .push((p.clone(), at, parent.clone(), label.clone()));
                    if p == file && parent == r.owner {
                        decl.push((at, ids(&n)))
                    }
                } else {
                    pool.push((
                        p.clone(),
                        at,
                        parent,
                        label,
                        if n.kind().contains("class") {
                            Set::new()
                        } else {
                            ids(&n)
                        },
                    ));
                }
            }
        }
        (r.declaration, r.ids) = one(decl, "receiver method")?;
        r.trace_helpers(&parse(f, file, l)?, pool);
        Ok(())
    }

    fn trace_helpers(&mut self, primary: &SgRoot, mut pool: Vec<Helper>) {
        let r = self;
        let mut types = Set::from([r.owner.clone()]);
        let mut used = r.ids.clone();

        for n in nodes(
            primary,
            &[
                "public_field_definition",
                "super_interfaces",
                "field_definition",
            ],
        ) {
            if owner(&n) == r.owner || n.kind() == "super_interfaces" {
                let names = ids(&n);
                if !names.is_disjoint(&used) || n.kind() == "super_interfaces" {
                    types.extend(names.clone());
                    used.extend(names);
                }
            }
        }
        for _ in 0..HELPER_DEPTH {
            let prior = used.clone();
            pool.retain(|(p, at, parent, label, body)| {
                if !prior.contains(label) {
                    return true;
                }
                if parent.is_empty() || types.contains(parent) {
                    r.helpers
                        .push((p.clone(), *at, parent.clone(), label.clone(), body.clone()));
                    used.extend(body.iter().cloned());
                } else {
                    r.candidates
                        .push((p.clone(), *at, parent.clone(), label.clone()));
                }
                false
            })
        }
    }
}
