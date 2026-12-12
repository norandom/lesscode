set -eu
cd /work/core/examples
cp guard.rs broad.inc
sed -i 's/mentions(node, name)/binds(node, name)/' guard.rs
cat >> guard.rs <<'RS'

fn binds(node: &SgNode, name: &str) -> bool {
    let source = node.field("module_name").map(|m| m.range());
    node.named_children().any(|child| {
        if Some(child.range()) == source {return false;}
        match child.kind().as_ref() {
            "wildcard_import" => true,
            "aliased_import" => child.field("alias").is_some_and(|a| a.text() == name),
            "dotted_name" => child.text().split('.').next() == Some(name),
            _ => false,
        }
    })
}
RS
cd ..
cargo build --locked --offline --example revised --example focused --example focused_adverse -j 6
timeout 120 /work/target/debug/examples/focused_adverse > /work/negative
cmp /work/negative /research/rd113/guarded.jsonl
timeout 120 /work/target/debug/examples/focused > /work/positive
cmp /work/positive /research/rd113/links.jsonl
