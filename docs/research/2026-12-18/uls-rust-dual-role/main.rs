use ast_grep_core::tree_sitter::StrDoc;
use ast_grep_core::{AstGrep, Node};
use ast_grep_language::SupportLang;
use std::fs;

fn walk<'a>(node: Node<'a, StrDoc<SupportLang>>, depth: usize, out: &mut Vec<(usize, Node<'a, StrDoc<SupportLang>>)>) {
    out.push((depth, node.clone()));
    for child in node.children() { walk(child, depth + 1, out); }
}

fn main() {
    let source = fs::read_to_string(std::env::args().nth(1).expect("source path")).unwrap();
    let lang: SupportLang = "rust".parse().unwrap();
    let tree = AstGrep::doc(StrDoc::try_new(&source, lang).unwrap());
    let mut nodes = Vec::new();
    walk(tree.root(), 0, &mut nodes);
    assert!(!nodes.iter().any(|(_, n)| n.is_error() || n.is_missing()), "parse error");
    for (depth, node) in nodes {
        if depth <= 3 && node.is_named() {
            let text = node.text().lines().next().unwrap_or("").trim().replace('\t', " ");
            println!("{}\t{}\t{}\t{}", depth, node.kind(), node.start_pos().line() + 1, text);
        }
    }
}
