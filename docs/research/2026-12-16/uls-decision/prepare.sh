set -eu
cp /kit/decision.rs native/examples/
sed -i 's/^mod reviewed_check;$/pub mod reviewed_check;/' native/src/step/mod.rs
sed -i 's/^fn finish(/pub fn finish(/' native/src/step/reviewed_check.rs
grep -q '^pub fn finish(' native/src/step/reviewed_check.rs
grep -q '^pub mod reviewed_check;' native/src/step/mod.rs
find native .kiro -type f | LC_ALL=C sort | xargs sha256sum > build.sha256
