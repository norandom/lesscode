#!/usr/bin/env bash
# Start with the exact compiled sources of R287 for both operations.
set -euo pipefail
s=docs/research/2026-12-15
d=${TRIAL:?}
w=$d/sg46
b=$d/verifier/src/bin
echo "f55098d66c9434eab126c9047436e3baf250d23b352ce16ce8b6a0c1d5fdb345  $s/sg54/receipts.tar.xz" | sha256sum -c -
mkdir "$d/r287"
tar xf "$s/sg54/receipts.tar.xz" -C "$d/r287"
(cd "$d/r287" && sha256sum --quiet -c SUMS)
a=$d/r287/out/engine
cmp "$a/Cargo.lock" "$d/verifier/Cargo.lock"
cmp "$a/Cargo.toml" "$d/verifier/Cargo.toml"
cp "$a"/*.rs "$b/"
mkdir -p "$b/verify"
cp "$a"/verify/*.rs "$b/verify/"
cp "$s/sg55"/{model,criterion}.rs "$b/"
git -C "$w/reply" show main:src/repair.rs > "$w/reference.rs"
(cd "$w" && echo 'd6bd4bd587fbfb0ddb3c1e8eeb772aa5cd6e949ed910892a46752834325a63fe  reference.rs' | sha256sum -c -
    sha256sum schedule discover reference.rs solver/usr/bin/z3 > adapter.sha256)
old=$(sha256sum "$d/r287/results/adapter.sha256" | cut -d' ' -f1)
hash=$(sha256sum "$w/adapter.sha256" | cut -d' ' -f1)
sed -i -e "s/$old/$hash/" -e '1a include!("model.rs");\ninclude!("criterion.rs");' \
   -e '/let probes = Command/,/^}/c\    boundary(\&id, "build")?;\n    criterion(\&id)\n}' \
   -e '/let expected = declaration()?/i\    if args.get(1).map(String::as_str) == Some("predict") { let (_, rows) = predictions(args.get(2).ok_or("source")?, \&domain()?)?; println!("{}", serde_json::to_string(\&rows)?); return Ok(()); }' "$b/bind.rs"
sed -i -e '/let probe = Command/,/ensure(probe.success()/c\    boundary(\&id, "pending")?;' \
   -e 's/"relation.json", "build.json"/"relation.json", "build.json", "base.ir.json", "step.ir.json"/' "$b/completion.rs"
if grep -nE 'python3|criterion.py|lower.py' "$b"/{bind,completion,live,model,criterion,relation,observers}.rs; then exit 1; fi
container=docs/research/2026-12-14/sg20/container.sh
bash "$container" cargo build --locked --offline --manifest-path verifier/Cargo.toml --bin bind --bin verify -j1 > "$w/results/build55.log" 2>&1
cp "$d/verifier/target/debug"/{bind,verify} "$w/"
(cd "$w" && sha256sum --quiet -c adapter.sha256)
sed 's/lower\.py/reference.rs/g' "$s/sg49/probe.py" > "$w/probe.py"
sed '/^cp .*probe.py/d' "$s/sg49/prepare.sh" | bash
