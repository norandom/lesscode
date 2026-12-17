set -eu
export RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu
export CARGO_HOME=/trial/local
mkdir -p local/registry
cp -r cargo/registry/index local/registry/
cp -as /trial/cargo/registry/cache local/registry/
id=index.crates.io-1949cf8c6b5b557f
cp javascript.crate local/registry/cache/$id/tree-sitter-javascript-0.25.0.crate
{ printf '\003\002\000\000\000etag: "isolated"\0000.25.0\000'; tr -d '\n' < grammar.json; printf '\000'; } > local/registry/index/$id/.cache/tr/ee/tree-sitter-javascript
cd source/native
cargo tree --offline -i tree-sitter-javascript > ../../tree
cd ../..
python3 - <<'PY'
import tomllib
def lock(path):
    return {p['name'] + ':' + p['version']: p for p in tomllib.load(open(path, 'rb'))['package']}
a, b = lock('old.lock'), lock('source/native/Cargo.lock')
assert b.pop('tree-sitter-javascript:0.25.0')['checksum'] == '68204f2abc0627a90bdf06e605f5c470aa26fdcb2081ea553a04bdad756693f5'
b['ast-grep-language:0.51.0']['dependencies'].remove('tree-sitter-javascript')
assert a == b
print('exactly one new package, existing versions unchanged')
PY
cat tree
