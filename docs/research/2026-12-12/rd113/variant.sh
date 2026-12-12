set -eu
cd examples
cp /research/rd113/guard.rs .
sed -e '1a include!("guard.rs");
' -e 's/|| conflict(\&root, local)/|| contested(\&root, local) || conflict(\&root, local)/' \
    -e '/let mut file = module_file/i\    check_parent(files, \&module)?;
' -e 's/if conflict(\&tree.root(), name)/if contested(\&tree.root(), name) || conflict(\&tree.root(), name)/' \
    rd113.rs > guarded.rs
sed -e 's/rd113.rs/guarded.rs/' -e 's/"parent_attribute"\]/"parent_attribute", "class_export"]/' \
    -e '/"parent_attribute" =>/i\                "class_export" => init.push_str("class f: pass\\n"),
' adverse.rs > guarded_adverse.rs
cd ..
cargo build --locked --offline --example guarded --example guarded_adverse -j 6
timeout 120 /work/target/debug/examples/guarded > /work/guarded.jsonl
cmp /work/guarded.jsonl /research/rd113/links.jsonl
timeout 120 /work/target/debug/examples/guarded_adverse
