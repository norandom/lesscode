set -euo pipefail
date -Iseconds > "$V/start354"
git archive 88d7c099 native model .kiro/vocabulary.toml .kiro/complexity-budgets.json .dagger dagger.json tools docs/examples/report-set docs/research/2026-12-15/sg56/{receipts.tar.xz,domain.rs} docs/experiments/annotation-driver/pack-guide-v3.md |tar xf - -C "$V"
cp "$BASE" "$V/base"
sha256sum "$V/base"
sed '/^git archive/d' "$T/setup.sh" > "$V/bootstrap.sh"
bash "$V/bootstrap.sh" > "$V/setup.log" 2>&1
docker run --rm --network none --user "$(id -u):$(id -g)" -v "$V:/trial" rust:1.98.1-bookworm cp /usr/bin/git /trial/bin/
sed '/^driver=Path/,/^probe=Path/{ /^probe=Path/!d; }' "$T/prepare.py" > "$V/observer.py"
cd "$V"
python3 -B observer.py
sed -n '/^for l in py js/,/^done/p' "$J/stage.sh" | sed 's/first.ledger/equivalent.ledger/' | bash -eu
cp "$I/observed_override.rs" native/tests/
mkdir previous
tar xf "$I/trial-delta.tar.xz" -C previous
cp previous/native/tests/fixtures/*.bundle native/tests/fixtures/
date -Iseconds
