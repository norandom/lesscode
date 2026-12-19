set -euo pipefail
date -Iseconds
mkdir "$V/package"
git archive 88d7c099 native model .kiro/vocabulary.toml .kiro/complexity-budgets.json .dagger dagger.json tools docs/examples/report-set docs/research/2026-12-15/sg56/{receipts.tar.xz,domain.rs} docs/experiments/annotation-driver/pack-guide-v3.md |tar xf - -C "$V/package"
cd "$V/package"
cp -r "$V/native/src/." native/src/
cp "$V/native/complexity-budgets.json" native/
cp "$V/native/tests/observed_override.rs" native/tests/
cp "$V/native/tests/fixtures/"{oracle.json,py.bundle,js.bundle} native/tests/fixtures/
tail -n +2 "$V/candidate.sha256" |sha256sum --quiet -c -
timeout 2700 dagger call evidence --source . --revision local-working-tree export --path "$V/installed" > "$V/installed.log" 2>&1 || { tail -18 "$V/installed.log";exit 1; }
tail -n +2 "$V/candidate.sha256" |sha256sum --quiet -c -
cd "$V/installed"
grep -H . *.exit-code
date -Iseconds
test "$(cat overall.exit-code)" = 0
test "$(grep -c '^record ' sg56/refusals.log)" = 12
test "$(grep -c '^guard ' sg56/refusals.log)" = 8
