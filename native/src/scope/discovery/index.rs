//! Preserve physical locations independently of the import namespace.
use super::{error, Inventory, ScopeError};
use crate::adapters::driver::tree::{ancestors, parse_clean, position, walk, SgNode, SgRoot};
use serde::Serialize;
use std::collections::BTreeMap;

#[derive(Clone, Debug, Serialize, PartialEq, Eq, PartialOrd, Ord)]
pub struct Site {
    pub file: String,
    pub line: usize,
    pub column: usize,
    pub end_line: usize,
    pub end_column: usize,
    pub owner: String,
    pub owner_line: Option<usize>,
    pub spelling: String,
    pub offset: usize,
}

fn declaration(node: &SgNode) -> bool {
    matches!(
        node.kind().as_ref(),
        "function_definition" | "class_definition"
    )
}

pub fn site(path: &str, node: &SgNode, spelling: &str) -> Site {
    let (line, column, end_line, end_column) = position(node);
    let mut names = Vec::new();
    let mut owner_line = None;
    for parent in ancestors(node).into_iter().filter(declaration) {
        if let Some(name) = parent.field("name") {
            owner_line.get_or_insert(position(&parent).0);
            names.push(name.text().into_owned());
        }
    }
    names.reverse();
    let owner = if names.is_empty() {
        "<module>".into()
    } else {
        names.join(".")
    };
    Site {
        file: path.into(),
        line,
        column,
        end_line,
        end_column,
        owner,
        owner_line,
        spelling: spelling.into(),
        offset: node.range().start,
    }
}

pub struct Index {
    pub trees: BTreeMap<String, SgRoot>,
    pub calls: Vec<Site>,
    pub definitions: Vec<Site>,
}

impl Index {
    pub fn build(inventory: &Inventory) -> Result<Self, ScopeError> {
        let mut trees = BTreeMap::new();
        let mut calls = Vec::new();
        let mut definitions = Vec::new();
        for (path, file) in &inventory.files {
            let tree = parse_clean(path, &file.text, "python").map_err(error)?;
            for node in walk(&tree.root()) {
                match node.kind().as_ref() {
                    "function_definition" => {
                        if let Some(name) = node.field("name") {
                            definitions.push(site(path, &node, &name.text()));
                        }
                    }
                    "call" => {
                        if let Some(callee) = node.field("function") {
                            calls.push(site(path, &node, &callee.text()));
                        }
                    }
                    _ => {}
                }
            }
            trees.insert(path.clone(), tree);
        }
        Ok(Self {
            trees,
            calls,
            definitions,
        })
    }

    pub fn seed(&self, path: &str, name: &str, line: Option<usize>) -> Result<&Site, ScopeError> {
        let found: Vec<_> = self
            .definitions
            .iter()
            .filter(|d| d.file == path && d.spelling == name && line.is_none_or(|n| d.line == n))
            .collect();
        match found.as_slice() {
            [only] => Ok(only),
            [] => Err(error(format!(
                "no matching Python declaration for {name} in {path}"
            ))),
            many => Err(error(format!(
                "ambiguous {name} in {path}, use --line with one of {:?}",
                many.iter().map(|d| d.line).collect::<Vec<_>>()
            ))),
        }
    }
}
