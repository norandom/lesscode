#!/usr/bin/env bash
# Run after SG49 setup. Assemble only in the isolated build.
set -euo pipefail
s=docs/research/2026-12-15
d=${TRIAL:?}
w=$d/sg46
b=$d/verifier/src/bin
mkdir "$w/live"
cp "$s/sg51/live.rs" "$b/"
(cd "$w" && sha256sum --quiet -c "$OLDPWD/$s/sg49/adapter.sha256")
sed -i -e 's/^import tempfile$/import os/' \
    -e 's/^out = Path(tempfile.*$/out = root\/"proofs"\/os.environ["SG51"]\nout.mkdir()/' \
    -e 's|root/"solver/usr/bin/z3"|root/"bind","solve"|' "$w/criterion.py"
hash=$(sha256sum "$w/criterion.py" | cut -d' ' -f1)
sed "s/^.*  criterion.py$/$hash  criterion.py/" "$s/sg49/adapter.sha256" > "$w/adapter.sha256"
hash=$(sha256sum "$w/adapter.sha256" | cut -d' ' -f1)
sed -e '1a include!("live.rs");' -e "s/9c969456b71371d94c4cd938b2e7798fd68ae5fdf7bda4bb55ca1b3187e62f57/$hash/" \
    -e '/Command::new("python3")/a\        .env("SG51", active_id()?)' \
    -e '/let status = Command::new("\/trial\/core")/i\    let pending = begin(work)?;' \
    -e '/^fn check(/,/^}/ { /std::process::exit/i\    finish(pending, status.code().unwrap_or(1))?;
    }' -e '/let expected = declaration()?/i\    if args.get(1).map(String::as_str) == Some("solve") { return solve(\&args[2..]); }' \
    "$s/sg49/bind.rs" > "$b/bind.rs"
bash docs/research/2026-12-14/sg20/container.sh cargo build --locked --offline --manifest-path verifier/Cargo.toml --bin bind > "$w/results/build51.log" 2>&1
cp "$d/verifier/target/debug/bind" "$w/"
(cd "$w" && sha256sum --quiet -c adapter.sha256)
