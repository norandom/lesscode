//! Structural leads in the admitted grammar. Names and receiver text are not runtime bindings.
use crate::adapters::driver::{
    calls::name_of,
    functions::{functions_of, Function},
    pack::Pack,
    sites::{file_sites, Site},
    tree::{parse_clean, position, walk},
    Kind,
};
use serde::Serialize;

#[derive(Serialize)]
pub struct Call {
    pub name: Option<String>,
    pub expression: String,
    pub span: (usize, usize, usize, usize),
    pub caller: Option<usize>,
}
#[derive(Serialize)]
pub struct Mention {
    pub kind: String,
    pub text: String,
    pub span: (usize, usize, usize, usize),
}

#[derive(Serialize)]
pub struct Leads {
    pub functions: Vec<Function>,
    pub calls: Vec<Call>,
    pub imports_and_exports: Vec<Mention>,
    pub possible_reads: Vec<Mention>,
    pub writes: Vec<Site>,
    pub truncated: bool,
}

const LIMIT: usize = 4096;
pub fn collect(pack: &Pack, path: &str, data: &[u8]) -> Result<Leads, String> {
    let text = std::str::from_utf8(data).map_err(|e| format!("{path}: {e}"))?;
    let tree = parse_clean(path, text, &pack.language)?;
    let functions = functions_of(pack, path, text)?;
    let mut calls = Vec::new();
    let mut imports_and_exports = Vec::new();
    let mut possible_reads = Vec::new();
    let mut truncated = false;
    for node in walk(&tree.root()) {
        let kind = node.kind();
        let span = position(&node);
        let mention = || Mention {
            kind: kind.to_string(),
            text: node.text().into_owned(),
            span,
        };
        let is_call = pack.calls.nodes.iter().any(|k| k == kind.as_ref());
        if is_call {
            let caller = functions.iter().rposition(|f| f.covers((span.0, span.1)));
            calls.push(Call {
                name: name_of(pack, &node),
                expression: node.text().into_owned(),
                span,
                caller,
            });
        }
        match kind.as_ref() {
            "import_statement"
            | "import_from_statement"
            | "export_statement"
            | "import_declaration"
            | "use_declaration"
            | "visibility_modifier"
            | "package_declaration"
            | "mod_item" => imports_and_exports.push(mention()),
            "attribute"
            | "member_expression"
            | "field_expression"
            | "field_access"
            | "subscript"
            | "subscript_expression"
            | "index_expression"
            | "identifier"
            | "field_identifier" => possible_reads.push(mention()),
            _ => (),
        }
        // Keep later calls and imports ahead of speculative identifier reads.
        if calls.len() + possible_reads.len() + imports_and_exports.len() > LIMIT {
            truncated = true;
            if possible_reads.pop().is_none() {
                if is_call {
                    calls.pop();
                } else {
                    imports_and_exports.pop();
                }
                break;
            }
        }
    }
    let writes = file_sites(pack, path, text)?
        .into_iter()
        .filter(|s| s.kind == Kind::StateWrite)
        .collect();
    Ok(Leads {
        functions,
        calls,
        imports_and_exports,
        possible_reads,
        writes,
        truncated,
    })
}
