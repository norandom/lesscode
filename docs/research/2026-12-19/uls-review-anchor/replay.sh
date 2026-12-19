# At checkout root with an empty isolated Linux scratch tree in V.
set -euo pipefail
A=$PWD/docs/research/2026-12-19/uls-review-anchor
B=$PWD/docs/research/2026-12-19/uls-artifact-identity
git archive e3f5593c native .kiro/vocabulary.toml .kiro/complexity-budgets.json |tar xf - -C "$V"
(cd "$B";sha256sum --quiet -c SHA256SUMS)
tar xf "$B/trial-delta.tar.xz" -C "$V"
cd "$V"
python3 -B "$A/stage.py"
cp "$A/controls.py" .
# Run the following in a prepared Rust 1.98.1 Linux container with
# this directory mounted as /trial, nextest 0.9.143 and rustfmt.
cat >control.sh <<'EOF'
set -eu
cd /trial
for l in js py;do git clone -qb main "native/tests/fixtures/$l.bundle" "$l-case";done
cargo fmt --manifest-path native/Cargo.toml --all
cargo build --locked --manifest-path native/Cargo.toml --bins --examples
native/target/debug/lesscode-core budgets --config native/complexity-budgets.json --root native/src --out /trial/budgets.json
python3 -B controls.py >calls.jsonl
cargo nextest run --locked --manifest-path native/Cargo.toml --test step_guard --test driver_parity --no-fail-fast
EOF
