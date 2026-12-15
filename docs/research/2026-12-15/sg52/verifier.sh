#!/usr/bin/env bash
set -euo pipefail
s=docs/research/2026-12-15
d=${TRIAL:?}
w=$d/sg46
v=$d/verifier/src/bin/verify
sed -e '/^bash /,$d' -e 's/mkdir "$v" "$w\/out"/mkdir "$v"/' "$s/sg51/verifier.sh" | bash
cp "$s/sg52/parent.rs" "$v/"
sed -i -e '3a include!("parent.rs");' -e '/^    clean: String,/d' \
    -e 's|std::env::var("CONTRACT")?|"/trial/out/contract.json"|' \
    -e 's|std::env::var("CONTRACT_SHA")?|fs::read_to_string("/trial/out/contract.sha256")?|' \
    -e '/let parents = git/,/let before = tree/c\        self.check_parent(commit)?;\n        let before = tree(\&self.candidate)?;' "$v/main.rs"
sed -n '/^bash /,$p' "$s/sg51/verifier.sh" | d="$d" w="$w" bash -e
