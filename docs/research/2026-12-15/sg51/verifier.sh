#!/usr/bin/env bash
set -euo pipefail
s=docs/research/2026-12-15
d=${TRIAL:?}
w=$d/sg46
v=$d/verifier/src/bin/verify
mkdir "$v" "$w/out"
sed '/^bash /,$d' "$s/sg50/build.sh" | bash
cp "$s/sg51/check_live.rs" "$v/"
sed -i -e '3a include!("check_live.rs");' -e '/^    pins: Value,/a\    clean: String,' \
    -e '/require(state == self.pins/a\        check_live(\&state, args)?;' \
    -e '/let clean = self.pins/c\        let clean = \&self.clean;' "$v/main.rs"
bash docs/research/2026-12-14/sg20/container.sh cargo build --locked --offline --manifest-path verifier/Cargo.toml --bin verify -j1 > "$w/out/verifier.log" 2>&1
cp "$d/verifier/target/debug/verify" "$w/"
