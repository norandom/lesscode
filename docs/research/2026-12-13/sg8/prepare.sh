# From the Lesscode checkout at 1de64ad, pass a fresh disposable workspace.
set -eu
dest=${1:?trial directory}
s=docs/research/2026-12-13/sg8
p=docs/experiments/state-consolidation/iterator-discovery
bin="$dest/native/src/bin/sg8"
mkdir -p "$bin" "$dest/.kiro"
cp .kiro/vocabulary.toml "$dest/.kiro/"
cp -r native/src native/Cargo.lock native/Cargo.toml native/adapters native/packs native/page native/bundled.json "$dest/native/"
cp "$p"/*.rs "$p/question.txt" "$s/trial.rs" "$bin/"
cp "$p/GuardReplay.java" "$s"/*.sh "$dest/"
cp "$s/../sg7/target-2.json" "$dest/rust.json"
sed -i 's/"tree-sitter-java"/"tree-sitter-c", "tree-sitter-cpp", "tree-sitter-java"/' "$dest/native/Cargo.toml"
sed -i 's/^fn main()/fn old_main()/' "$bin/main.rs"
echo 'include!("trial.rs");' >> "$bin/main.rs"
echo 'pub(super) fn lower(p: &Path) -> Result<Value> { Ok(extract(p)?.evidence) }' >> "$bin/guard_trial.rs"
