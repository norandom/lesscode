use ast_grep_core::tree_sitter::StrDoc;
use ast_grep_core::{AstGrep, Node};
use ast_grep_language::SupportLang;
use std::fs;

fn walk<'a>(node: Node<'a, StrDoc<SupportLang>>, out: &mut Vec<Node<'a, StrDoc<SupportLang>>>) {
    out.push(node.clone());
    for child in node.children() { walk(child, out); }
}

fn main() {
    let source = fs::read_to_string(std::env::args().nth(1).expect("source path")).unwrap();
    let lang: SupportLang = "java".parse().unwrap();
    let tree = AstGrep::doc(StrDoc::try_new(&source, lang).unwrap());
    let mut nodes = Vec::new();
    walk(tree.root(), &mut nodes);
    assert!(!nodes.iter().any(|n| n.is_error() || n.is_missing()), "parse error");
    for method in nodes.iter().filter(|n| n.kind() == "method_declaration") {
        let Some(name) = method.field("name") else { continue };
        let name = name.text();
        if name != "testRemoveError1" && name != "testCircularFifoQueueCircular" { continue; }
        println!("METHOD\t{}\t{}", method.start_pos().line() + 1, name);
        let Some(body) = method.field("body") else { continue };
        let mut body_nodes = Vec::new();
        walk(body, &mut body_nodes);
        for node in body_nodes {
            if node.kind() == "local_variable_declaration" {
                let typ = node.field("type").map(|n| n.text().to_string()).unwrap_or_default();
                for decl in node.children().filter(|n| n.kind() == "variable_declarator") {
                    let name = decl.field("name").map(|n| n.text().to_string()).unwrap_or_default();
                    let value = decl.field("value").map(|n| n.text().to_string()).unwrap_or_default();
                    println!("LOCAL\t{}\t{}\t{}\t{}", node.start_pos().line() + 1, typ, name, value);
                }
            }
            if node.kind() == "method_invocation" {
                let receiver = node.field("object").map(|n| n.text().to_string()).unwrap_or_default();
                let name = node.field("name").map(|n| n.text().to_string()).unwrap_or_default();
                if name == "add" {
                    println!("CALL\t{}\t{}\t{}", node.start_pos().line() + 1, receiver, name);
                }
            }
        }
    }
}
