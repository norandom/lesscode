//! Read-only syntax facts. Do not lose callers outside mutation boundaries.
use super::{java, javascript, python, rust, At, BTreeMap, BTreeSet, SgNode};
use crate::adapters::driver::tree::{ancestors, parse_clean, position, walk};
#[derive(Default)]
pub(super) struct Facts {
    pub(super) names: BTreeMap<String, Vec<At>>,
    pub(super) top: BTreeMap<At, String>,
    pub(super) enclosing: BTreeMap<At, (String, At)>,
    pub(super) direct: BTreeSet<At>,
    pub(super) hazards: BTreeMap<At, String>,
}

fn declaration(lang: &str, node: &SgNode) -> bool {
    let Some(parent) = node.parent() else {
        return false;
    };
    match lang {
        "python" => python::definition(node, &parent),
        "javascript" | "typescript" => javascript::definition(node, &parent),
        "rust" => rust::definition(node, &parent),
        "java" => java::definition(node, &parent),
        _ => false,
    }
}

impl Facts {
    fn caller(&mut self, n: &SgNode, at: At) {
        // Mutation selection excludes Rust test functions. Their calls still have an owner.
        if let Some(owner) = ancestors(n).iter().find(|p| {
            matches!(
                p.kind().as_ref(),
                "function_item"
                    | "function_declaration"
                    | "function_definition"
                    | "method_declaration"
                    | "method_definition"
                    | "arrow_function"
                    | "lambda"
                    | "closure_expression"
                    | "function_expression"
            )
        }) {
            let (l, c, _, _) = position(owner);
            let name = owner
                .field("name")
                .map(|n| n.text().into_owned())
                .unwrap_or_else(|| "<anonymous>".into());
            self.enclosing.insert(at, (name, (l, c)));
        }
    }

    pub(super) fn collect(path: &str, lang: &str, bytes: &[u8]) -> Result<Self, String> {
        let tree = parse_clean(
            path,
            std::str::from_utf8(bytes).map_err(|e| e.to_string())?,
            lang,
        )?;
        let mut facts = Self::default();
        for n in walk(&tree.root()) {
            let kind = n.kind();
            let (line, col, _, _) = position(&n);
            let at = (line, col);
            if matches!(
                kind.as_ref(),
                "call" | "call_expression" | "method_invocation" | "object_creation_expression"
            ) {
                facts.caller(&n, at);
            }
            if kind.ends_with("identifier") || kind == "shorthand_property_identifier_pattern" {
                let name = n.text().into_owned();
                if matches!(
                    name.as_str(),
                    "eval" | "exec" | "globals" | "setattr" | "__import__"
                ) {
                    facts.hazards.insert(at, name.clone());
                }
                facts.names.entry(name).or_default().push(at);
            }
            if matches!(
                kind.as_ref(),
                "attribute_item"
                    | "inner_attribute_item"
                    | "macro_invocation"
                    | "wildcard_import"
                    | "with_statement"
                    | "use_declaration"
                    | "package_declaration"
                    | "import_declaration"
                    | "decorator"
            ) && !(kind == "attribute_item" && n.text() == "#[test]")
            {
                facts.hazards.insert(at, kind.to_string());
            }
            if matches!(
                kind.as_ref(),
                "import_statement" | "mod_item" | "class_declaration"
            ) && n.parent().is_some_and(|p| p.parent().is_none())
            {
                facts.top.insert(
                    at,
                    n.text().split_whitespace().collect::<Vec<_>>().join(" "),
                );
            }
            if declaration(lang, &n) {
                facts.direct.insert(at);
            }
        }
        Ok(facts)
    }
    pub(super) fn occurrences(&self, name: &str) -> usize {
        self.names.get(name).map_or(0, Vec::len)
    }
    pub(super) fn imports(&self, before: At) -> impl Iterator<Item = &str> {
        self.top.range(..before).map(|(_, text)| text.as_str())
    }
}
