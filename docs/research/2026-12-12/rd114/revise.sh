set -eu
cd /work/core/examples
sed -e 's/fn conflict(root: \&SgNode, local: \&str)/fn conflict_at(root: \&SgNode, local: \&str, member: Option<\&str>)/' \
    -e 's/lhs.text().starts_with(\&format!("{local}."))/member.map_or_else(|| lhs.text().starts_with(\&format!("{local}.")), |attr| lhs.text()==format!("{local}.{attr}"))/' \
    -e 's/conflict(\&root, local)/conflict_at(\&root, local, Some(name))/' \
    -e '/^fn module_file/i fn conflict(root:\&SgNode,local:\&str)->bool {conflict_at(root,local,None)}' guarded.rs > focused.rs
sed 's/guarded.rs/focused.rs/' guarded_adverse.rs > focused_adverse.rs
sed '/^fn main()/,$d' focused.rs > focused.inc
sed -e 's/links.inc/focused.inc/' \
    -e '/let evidence = if resolved.is_none()/i\            let direct = || {\n                let (origin, lines) = imports(\&root,path,seed)?;\n                let (module, symbol) = origin.rsplit_once(\x27/\x27)?;\n                if symbol!=seed || module_file(\&files,module)? != *source || lines.len()!=1 || lines[0]>=at.0\n                    || contested(\&root,seed) || conflict(\&root,seed) {return None;}\n                Some(json!({"imports":lines,"definition":[source,start,seed]}))\n            };' \
    -e '/link(\&files, path, at.0, \&name)/a\            } else if resolved.is_none() \&\& name==*seed {direct()' \
    -e '/rows.push(json!(\["field mention"/a\        } else if attrs.iter().any(|a| a.rsplit_once(\x27.\x27).map(|p|p.1)==name.rsplit_once(\x27.\x27).map(|p|p.1)) {\n            rows.push(json!(["receiver unknown",path,line,name]));' seed.rs > revised.rs
cd ..
cargo build --locked --offline --example revised --example focused --example focused_adverse -j 6
timeout 120 /work/target/debug/examples/focused_adverse > /work/negative
cmp /work/negative /research/rd113/guarded.jsonl
timeout 120 /work/target/debug/examples/focused > /work/positive
cmp /work/positive /research/rd113/links.jsonl
