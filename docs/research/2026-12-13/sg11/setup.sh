set -eu
cd /trial
sha256sum -c /day/sg11/inputs.sha256
mkdir day
cp -r /day/sg[4567] day/
(cd day/sg6 && patch -p1 < ../sg7/requests.patch)
mkdir -p lower/src
cp day/sg6/Cargo.toml.example lower/Cargo.toml
cp day/sg6/Cargo.lock.example lower/Cargo.lock
sed '/^fn main()/,$d;s/^fn lower/pub fn lower/;/^use std::fs;/d' day/sg5/lower.rs >lower/src/stop.rs
sed '/^fn main()/,$d' day/sg6/main.rs > lower/src/main.rs
cat /day/sg11/check.rs >>lower/src/main.rs
cargo build --locked --manifest-path lower/Cargo.toml
cp src/model/tests/measure.rs orig-test.rs
sed -i 's/"attempts":attempts/"attempts":attempts,"record":row/' day/sg6/runner.rs
# Generate the unchanged SG7 observer, without preparing any arm or census.
mkdir -p observer/model/examples
sed -n '/^# Extract/,/^} > src/p' day/sg6/prepare.sh | sed 's@> src/@> observer/@' | sh -e
cd src
git init -q -b main
git config user.name Codex
git config user.email codex@localhost
git add -f .
git commit -qm original
git switch -qc step/trial
mkdir -p .kiro/specs/trial
cp /day/sg11/step.json .kiro/specs/trial/
git add -f .kiro/specs/trial/step.json
git commit -qm declare
patch -p1 < /day/sg4/candidate.patch
sed -i 's/above(observed.not_run, trials, NOT_RUN_AT_MOST)/observed.not_run > trials.div_ceil(5)/' model/src/measure.rs
git commit -qam rounding
