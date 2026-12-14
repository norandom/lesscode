#!/usr/bin/env bash
set -euo pipefail
day=docs/research/2026-12-14
d=${TRIAL:?}
pin=e9ae411c779db8ffb3ddd6c95fc8ed1ab5308235
mkdir -p "$d"/{reply/src,reply/tests,results/sg38,proofs}
for name in repair request error; do
    git show "$pin:model/src/$name.rs" > "$d/reply/src/$name.rs"
done
git show "$pin:model/tests/repair.rs" > "$d/reply/tests/repair.rs"
sed -e 's/lesscode-core/lesscode-model/' -e 's/2021/2024/' "$d/src/Cargo.toml" > "$d/reply/Cargo.toml"
sed 's/lesscode-core/lesscode-model/' "$d/src/Cargo.lock" > "$d/reply/Cargo.lock"
cat > "$d/reply/src/lib.rs" <<'RUST'
pub mod error;
pub mod request;
pub mod repair;
pub use error::CallError;
pub use request::{CallRequest, Reply, Sent, Stop};
RUST
cp "$day/sg38/main.rs" "$d/reply/src/"
cp "$day/sg38/variants.py" "$d/"
curl -fsSL --retry 3 https://files.pythonhosted.org/packages/34/38/b735a58c1c2f60a168a678ca27b4c1a9df725d0bf2d1a8a1c571c033111e/tree_sitter-0.25.2-cp311-cp311-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl -o "$d/parser.zip"
curl -fsSL --retry 3 https://files.pythonhosted.org/packages/ba/72/8ee8cf2bd51bc402531da7d8741838a4ea632b46a8c1e2df9968c7326cc7/tree_sitter_rust-0.24.0-cp39-abi3-manylinux_2_5_x86_64.manylinux1_x86_64.manylinux_2_17_x86_64.manylinux2014_x86_64.whl -o "$d/rust.zip"
cd "$d"
sha256sum -c <<'PINS'
3e65ae456ad0d210ee71a89ee112ac7e72e6c2e5aac1b95846ecc7afa68a194c  parser.zip
bf2c1f4b87df568352a9e523600af7cb32c5748dc75275f4794d6f811ab13dfe  rust.zip
PINS
python3 -m zipfile -e parser.zip .
python3 -m zipfile -e rust.zip .
