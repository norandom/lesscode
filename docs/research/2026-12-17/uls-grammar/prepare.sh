set -eu
mkdir -p "$W"/{source,kit,cargo/registry,tools}
git archive 9130349 native .kiro/vocabulary.toml | tar xf - -C "$W/source"
cp "$K/grammar.json" "$W/"
cp "$K"/*.sh "$W/kit/"
cp "$HOME/.cache/lesscode/uls-a-evidence/core" "$W/tools/prior"
cp "$(command -v cargo-nextest)" "$W/tools/"
cp "$NODE" "$W/tools/node"
cd "$W"
tar xf "$L/uls-a/inputs.tar.xz"
tar xf "$L/uls-a/real.tar.xz"
tar xf "$L/uls-d/inputs.tar.xz"
sha256sum --quiet -c out/files.sha256 "$L/uls-d/inputs.sha256"
test -e javascript.crate || curl -fsSL --max-time 40 https://static.crates.io/crates/tree-sitter-javascript/tree-sitter-javascript-0.25.0.crate -o javascript.crate
echo '68204f2abc0627a90bdf06e605f5c470aa26fdcb2081ea553a04bdad756693f5  javascript.crate' | sha256sum -c -
cd source/native
cp Cargo.lock ../../old.lock
sed -i 's/"tree-sitter-java",/"tree-sitter-java", "tree-sitter-javascript",/' Cargo.toml
sed 's/"typescript"/"javascript"/' packs/typescript.json > packs/javascript.json
sed -i '/packs\/java.json/p; /packs\/java.json/s/java.json/javascript.json/' src/adapters/driver/registry.rs
sed -i '/"java" => Ok("java"),/a\        "javascript" | "js" => Ok("javascript"),
s/rust, java, typescript, python/rust, java, javascript, typescript, python/' src/cli_deconvolute.rs
